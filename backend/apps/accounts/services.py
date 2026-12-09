import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from django.conf import settings
from django.db import IntegrityError, transaction

from .models import AuditLog, RefreshToken, Role, User

password_hasher = PasswordHasher()
ROLE_NAMES = {"Super Admin", "Municipal Admin", "Ward Officer", "Field Staff", "Urban Planner", "Data Analyst", "Citizen"}


def hash_password(password):
    return password_hasher.hash(password)


def verify_password(password, password_hash):
    try:
        return password_hasher.verify(password_hash, password)
    except VerifyMismatchError:
        return False


def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def role_name(user):
    return user.role.role_name if user.role_id and user.role else "Citizen"


def create_user(*, full_name, email, password, role="Citizen", phone=None, account_status=None):
    email = email.strip().lower()
    if role not in ROLE_NAMES:
        raise ValueError("Unknown role")
    if User.objects.filter(email=email).exists():
        raise ValueError("An account with this email already exists")
    try:
        role_row = Role.objects.get(role_name=role)
        return User.objects.create(
            id=str(uuid4()),
            full_name=full_name.strip(),
            email=email,
            phone=phone,
            password_hash=hash_password(password),
            role=role_row,
            account_status=account_status or ("active" if role == "Citizen" else "pending"),
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
    except Role.DoesNotExist as error:
        raise RuntimeError("Role catalogue is not initialized") from error
    except IntegrityError as error:
        raise ValueError("An account with this email already exists") from error


def access_token(user):
    now = datetime.now(timezone.utc)
    return jwt.encode(
        {"sub": user.id, "role": role_name(user), "typ": "access", "iat": now, "exp": now + timedelta(minutes=settings.ACCESS_TOKEN_MINUTES)},
        settings.AUTH_SECRET,
        algorithm="HS256",
    )


def issue_tokens(user):
    raw_refresh = secrets.token_urlsafe(48)
    RefreshToken.objects.create(
        id=str(uuid4()),
        user=user,
        token_hash=token_hash(raw_refresh),
        expires_at=datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_DAYS),
        created_at=datetime.now(timezone.utc),
    )
    return access_token(user), raw_refresh


def audit(user, action, resource, request=None):
    AuditLog.objects.create(
        id=str(uuid4()),
        user=user,
        action=action,
        resource=resource,
        ip_address=request.META.get("REMOTE_ADDR") if request else None,
        created_at=datetime.now(timezone.utc),
    )
