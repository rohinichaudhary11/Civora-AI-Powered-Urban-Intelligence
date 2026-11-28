from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import Cookie, Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import settings
from .db import get_db
from .models import AuditLog, RefreshToken, Role, User

password_hasher = PasswordHasher()
bearer = HTTPBearer(auto_error=False)
ROLE_NAMES = {"Super Admin", "Municipal Admin", "Ward Officer", "Field Staff", "Urban Planner", "Data Analyst", "Citizen"}
PRIVILEGED_ROLES = ROLE_NAMES - {"Citizen"}

def hash_password(password: str) -> str:
    return password_hasher.hash(password)

def verify_password(password: str, password_hash: str) -> bool:
    try:
        return password_hasher.verify(password_hash, password)
    except VerifyMismatchError:
        return False

def _access_token(user: User, role_name_value: str) -> str:
    now = datetime.now(timezone.utc)
    return jwt.encode({"sub": user.id, "role": role_name_value, "typ": "access", "iat": now, "exp": now + timedelta(minutes=settings.access_token_minutes)}, settings.auth_secret, algorithm="HS256")

def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

def issue_tokens(db: Session, user: User, role_name_value: str) -> tuple[str, str]:
    refresh = secrets.token_urlsafe(48)
    db.add(RefreshToken(user_id=user.id, token_hash=_token_hash(refresh), expires_at=datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_days)))
    return _access_token(user, role_name_value), refresh

def role_name(db: Session, user: User) -> str:
    role = db.get(Role, user.role_id)
    return role.role_name if role else "Citizen"

def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer), access_token: str | None = Cookie(default=None, alias="nagar_access_token"), db: Session = Depends(get_db)) -> User:
    raw_token = credentials.credentials if credentials else access_token
    if raw_token is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    try:
        payload = jwt.decode(raw_token, settings.auth_secret, algorithms=["HS256"])
        if payload.get("typ") != "access" or not payload.get("sub"):
            raise ValueError
    except (jwt.InvalidTokenError, ValueError) as error:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired access token") from error
    user = db.get(User, payload["sub"])
    if user is None or user.account_status != "active":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is not active")
    return user

def require_roles(*allowed_roles: str):
    def dependency(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> User:
        if role_name(db, user) not in allowed_roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        return user
    return dependency

def audit(db: Session, user_id: str | None, action: str, resource: str, request: Request | None = None) -> None:
    db.add(AuditLog(user_id=user_id, action=action, resource=resource, ip_address=request.client.host if request and request.client else None))

def create_user(db: Session, *, full_name: str, email: str, password: str, role: str = "Citizen", phone: str | None = None, account_status: str | None = None) -> User:
    normalized = email.strip().lower()
    if role not in ROLE_NAMES:
        raise HTTPException(status_code=422, detail="Unknown role")
    if db.scalar(select(User).where(User.email == normalized)):
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    role_row = db.scalar(select(Role).where(Role.role_name == role))
    if role_row is None:
        raise HTTPException(status_code=500, detail="Role catalogue is not initialized")
    user = User(full_name=full_name.strip(), email=normalized, phone=phone, password_hash=hash_password(password), role_id=role_row.id, account_status=account_status or ("active" if role == "Citizen" else "pending"))
    db.add(user)
    return user
