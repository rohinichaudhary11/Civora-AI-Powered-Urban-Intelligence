import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .auth import PRIVILEGED_ROLES, audit, create_user, get_current_user, issue_tokens, role_name, verify_password, hash_password
from .db import get_db
from .models import Invitation, PasswordResetToken, RefreshToken, Role, User
from .email_service import send_email
from .schemas import InvitationCreate, InvitationRead, InvitationRegistration, LoginRequest, PasswordResetConfirm, PasswordResetRequest, RefreshRequest, RegisterRequest, RoleUpdate, TokenResponse, UserRead, UserStatusUpdate

router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])

def set_auth_cookies(response: Response, access: str, refresh: str) -> None:
    secure = __import__("app.config", fromlist=["settings"]).settings.cookie_secure
    response.set_cookie("nagar_access_token", access, httponly=True, secure=secure, samesite="lax", max_age=1800, path="/")
    response.set_cookie("nagar_refresh_token", refresh, httponly=True, secure=secure, samesite="lax", max_age=1209600, path="/api/v1/auth")
    response.set_cookie("nagar_csrf_token", secrets.token_urlsafe(32), httponly=False, secure=secure, samesite="lax", max_age=1800, path="/")

def clear_auth_cookies(response: Response) -> None:
    response.delete_cookie("nagar_access_token", path="/")
    response.delete_cookie("nagar_refresh_token", path="/api/v1/auth")
    response.delete_cookie("nagar_csrf_token", path="/")

def user_read(db: Session, user: User) -> dict:
    return {"id": user.id, "full_name": user.full_name, "email": user.email, "phone": user.phone, "role": role_name(db, user), "account_status": user.account_status, "created_at": user.created_at, "last_login": user.last_login}

@router.get("/roles")
def list_roles(db: Session = Depends(get_db)) -> list[dict]:
    return [{"role": row.role_name, "description": row.description, "public_registration": row.role_name == "Citizen"} for row in db.scalars(select(Role).order_by(Role.role_name)).all()]

@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, response: Response, db: Session = Depends(get_db)) -> dict:
    if payload.password != payload.confirm_password:
        raise HTTPException(status_code=422, detail="Passwords do not match")
    if not payload.terms_accepted:
        raise HTTPException(status_code=422, detail="Terms and conditions must be accepted")
    if payload.role != "Citizen":
        raise HTTPException(status_code=403, detail="Privileged accounts require an invitation or administrator approval")
    user = create_user(db, full_name=payload.full_name, email=payload.email, password=payload.password, role="Citizen", phone=payload.phone, account_status="active")
    db.flush()
    access, refresh = issue_tokens(db, user, role_name(db, user))
    set_auth_cookies(response, access, refresh)
    audit(db, user.id, "register", "user", request)
    db.commit()
    db.refresh(user)
    return user_read(db, user)

@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)) -> dict:
    user = db.scalar(select(User).where(User.email == payload.email.strip().lower()))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if user.account_status != "active":
        raise HTTPException(status_code=403, detail=f"Account is {user.account_status}; approval is required before login")
    user.last_login = datetime.now(timezone.utc)
    access, refresh = issue_tokens(db, user, role_name(db, user))
    set_auth_cookies(response, access, refresh)
    audit(db, user.id, "login", "session", request)
    db.commit()
    return {"access_token": access, "refresh_token": refresh, "user": user_read(db, user)}

@router.post("/refresh", response_model=TokenResponse)
def refresh(payload: RefreshRequest | None = None, refresh_cookie: str | None = Cookie(default=None, alias="nagar_refresh_token"), response: Response = None, db: Session = Depends(get_db)) -> dict:
    raw_refresh = payload.refresh_token if payload else refresh_cookie
    if not raw_refresh: raise HTTPException(status_code=401, detail="Refresh token is required")
    token = db.scalar(select(RefreshToken).where(RefreshToken.token_hash == __import__("hashlib").sha256(raw_refresh.encode()).hexdigest()))
    now = datetime.now(timezone.utc)
    if token is None or token.revoked_at is not None or token.expires_at <= now:
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")
    user = db.get(User, token.user_id)
    if user is None or user.account_status != "active":
        raise HTTPException(status_code=403, detail="Account is not active")
    token.revoked_at = now
    access, refresh_token = issue_tokens(db, user, role_name(db, user))
    set_auth_cookies(response, access, refresh_token)
    db.commit()
    return {"access_token": access, "refresh_token": refresh_token, "user": user_read(db, user)}

@router.post("/logout")
def logout(payload: RefreshRequest | None = None, refresh_cookie: str | None = Cookie(default=None, alias="nagar_refresh_token"), response: Response = None, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    raw_refresh = payload.refresh_token if payload else refresh_cookie
    token = db.scalar(select(RefreshToken).where(RefreshToken.user_id == user.id, RefreshToken.token_hash == __import__("hashlib").sha256(raw_refresh.encode()).hexdigest())) if raw_refresh else None
    if token:
        token.revoked_at = datetime.now(timezone.utc)
        db.commit()
    clear_auth_cookies(response)
    return {"status": "ok"}

@router.get("/me", response_model=UserRead)
def current_user(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    return user_read(db, user)

@router.get("/users", response_model=list[UserRead])
def list_users(search: str = "", role: str | None = None, account_status: str | None = None, limit: int = 50, offset: int = 0, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[dict]:
    if role_name(db, user) not in {"Super Admin", "Municipal Admin"}:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    query = select(User)
    if search: query = query.where((User.full_name.ilike(f"%{search}%")) | (User.email.ilike(f"%{search}%")))
    if account_status: query = query.where(User.account_status == account_status)
    if role:
        role_row = db.scalar(select(Role).where(Role.role_name == role))
        if role_row: query = query.where(User.role_id == role_row.id)
    return [user_read(db, item) for item in db.scalars(query.order_by(User.created_at.desc()).limit(min(limit, 100)).offset(offset)).all()]

@router.patch("/users/{user_id}/status", response_model=UserRead)
def update_user_status(user_id: str, payload: UserStatusUpdate, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    if role_name(db, user) not in {"Super Admin", "Municipal Admin"}:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    target = db.get(User, user_id)
    if target is None: raise HTTPException(status_code=404, detail="User not found")
    if role_name(db, target) == "Super Admin" and role_name(db, user) != "Super Admin":
        raise HTTPException(status_code=403, detail="Municipal Admin cannot modify Super Admin accounts")
    target.account_status = "active" if payload.account_status == "approved" else payload.account_status
    audit(db, user.id, "update_user_status", f"user:{target.id}", request)
    db.commit(); db.refresh(target)
    return user_read(db, target)

@router.patch("/users/{user_id}/role", response_model=UserRead)
def update_user_role(user_id: str, payload: RoleUpdate, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    if role_name(db, user) != "Super Admin": raise HTTPException(status_code=403, detail="Only Super Admin can assign roles")
    target = db.get(User, user_id); target_role = db.scalar(select(Role).where(Role.role_name == payload.role))
    if target is None or target_role is None: raise HTTPException(status_code=404, detail="User or role not found")
    target.role_id = target_role.id
    audit(db, user.id, "update_user_role", f"user:{target.id}", request)
    db.commit(); db.refresh(target)
    return user_read(db, target)

@router.post("/users", response_model=UserRead, status_code=201)
def create_managed_user(payload: RegisterRequest, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    actor_role = role_name(db, user)
    if actor_role not in {"Super Admin", "Municipal Admin"}: raise HTTPException(status_code=403, detail="Insufficient permissions")
    if payload.role == "Super Admin" and actor_role != "Super Admin": raise HTTPException(status_code=403, detail="Only Super Admin can create Super Admin accounts")
    managed = create_user(db, full_name=payload.full_name, email=payload.email, password=payload.password, role=payload.role, phone=payload.phone, account_status="pending")
    audit(db, user.id, "create_managed_user", f"user:{managed.id}", request)
    db.commit(); db.refresh(managed)
    return user_read(db, managed)

@router.post("/invitations", response_model=InvitationRead, status_code=201)
def create_invitation(payload: InvitationCreate, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    actor = role_name(db, user)
    if actor not in {"Super Admin", "Municipal Admin"} or (payload.role == "Super Admin" and actor != "Super Admin"):
        raise HTTPException(status_code=403, detail="You are not authorized to invite this role")
    role = db.scalar(select(Role).where(Role.role_name == payload.role))
    if role is None or payload.role == "Citizen": raise HTTPException(status_code=422, detail="Invitations are only for administrative roles")
    raw = secrets.token_urlsafe(48)
    invitation = Invitation(email=payload.email.strip().lower(), role_id=role.id, token_hash=hashlib.sha256(raw.encode()).hexdigest(), expires_at=datetime.now(timezone.utc) + timedelta(hours=payload.expires_in_hours), invited_by=user.id)
    db.add(invitation); db.flush()
    try: delivery = send_email(invitation.email, "NagarPravah administrative invitation", f"Complete your NagarPravah registration using this invitation token: {raw}\nIt expires at {invitation.expires_at.isoformat()}.")
    except RuntimeError as error: db.rollback(); raise HTTPException(status_code=503, detail="Email delivery is not configured") from error
    audit(db, user.id, "invitation_created", f"invitation:{invitation.id}", request); db.commit(); db.refresh(invitation)
    return {"id": invitation.id, "email": invitation.email, "role": payload.role, "expires_at": invitation.expires_at, "used_at": invitation.used_at, "revoked_at": invitation.revoked_at, "created_at": invitation.created_at}

@router.get("/invitations", response_model=list[InvitationRead])
def list_invitations(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> list[dict]:
    if role_name(db, user) not in {"Super Admin", "Municipal Admin"}: raise HTTPException(status_code=403, detail="Insufficient permissions")
    rows = db.scalars(select(Invitation).order_by(Invitation.created_at.desc()).limit(100)).all()
    return [{"id": row.id, "email": row.email, "role": role_name(db, db.get(Role, row.role_id)) if False else db.get(Role, row.role_id).role_name, "expires_at": row.expires_at, "used_at": row.used_at, "revoked_at": row.revoked_at, "created_at": row.created_at} for row in rows]

@router.post("/invitations/{invitation_id}/revoke")
def revoke_invitation(invitation_id: str, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    if role_name(db, user) not in {"Super Admin", "Municipal Admin"}: raise HTTPException(status_code=403, detail="Insufficient permissions")
    invitation = db.get(Invitation, invitation_id)
    if invitation is None: raise HTTPException(status_code=404, detail="Invitation not found")
    invitation.revoked_at = datetime.now(timezone.utc); audit(db, user.id, "invitation_revoked", f"invitation:{invitation.id}", request); db.commit()
    return {"status": "revoked"}

@router.post("/register/invited", response_model=UserRead, status_code=201)
def register_invited(payload: InvitationRegistration, request: Request, db: Session = Depends(get_db)) -> dict:
    if payload.password != payload.confirm_password or not payload.terms_accepted: raise HTTPException(status_code=422, detail="Registration details are invalid")
    invitation = db.scalar(select(Invitation).where(Invitation.token_hash == hashlib.sha256(payload.token.encode()).hexdigest()))
    now = datetime.now(timezone.utc)
    if invitation is None or invitation.used_at or invitation.revoked_at or invitation.expires_at <= now: raise HTTPException(status_code=400, detail="Invitation is invalid or expired")
    role = db.get(Role, invitation.role_id)
    user = create_user(db, full_name=payload.full_name, email=invitation.email, password=payload.password, role=role.role_name, phone=payload.phone, account_status="active")
    invitation.used_at = now; audit(db, user.id, "invitation_accepted", f"invitation:{invitation.id}", request); db.commit(); db.refresh(user)
    return user_read(db, user)

@router.post("/password/forgot")
def forgot_password(payload: PasswordResetRequest, request: Request, db: Session = Depends(get_db)) -> dict:
    user = db.scalar(select(User).where(User.email == payload.email.strip().lower()))
    if user:
        raw = secrets.token_urlsafe(48); db.add(PasswordResetToken(user_id=user.id, token_hash=hashlib.sha256(raw.encode()).hexdigest(), expires_at=datetime.now(timezone.utc) + timedelta(minutes=30)))
        try: send_email(user.email, "NagarPravah password reset", f"Use this reset token within 30 minutes: {raw}")
        except RuntimeError: pass
        audit(db, user.id, "password_reset_requested", "password", request); db.commit()
    return {"message": "If that email is registered, password reset instructions have been sent."}

@router.post("/password/reset")
def reset_password(payload: PasswordResetConfirm, request: Request, db: Session = Depends(get_db)) -> dict:
    if payload.password != payload.confirm_password: raise HTTPException(status_code=422, detail="Passwords do not match")
    record = db.scalar(select(PasswordResetToken).where(PasswordResetToken.token_hash == hashlib.sha256(payload.token.encode()).hexdigest()))
    now = datetime.now(timezone.utc)
    if record is None or record.used_at or record.expires_at <= now: raise HTTPException(status_code=400, detail="Reset token is invalid or expired")
    user = db.get(User, record.user_id); user.password_hash = hash_password(payload.password); record.used_at = now; audit(db, user.id, "password_reset_completed", "password", request); db.commit()
    return {"message": "Password updated successfully."}
