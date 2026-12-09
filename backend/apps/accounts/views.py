import hashlib
import secrets
from datetime import datetime, timezone
from uuid import uuid4

from django.conf import settings
from django.db import transaction
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import RefreshToken, Role, User
from .models import AuditLog, Invitation, PasswordResetToken
from .serializers import InvitationCreateSerializer, InvitationRegistrationSerializer, InvitationSerializer, LoginSerializer, PasswordResetConfirmSerializer, PasswordResetRequestSerializer, RefreshSerializer, RegisterSerializer, RoleSerializer, RoleUpdateSerializer, UserReadSerializer, UserStatusSerializer
from .services import audit, create_user, hash_password, issue_tokens, role_name, token_hash, verify_password


def set_auth_cookies(response, access, refresh):
    secure = settings.SESSION_COOKIE_SECURE
    response.set_cookie("nagar_access_token", access, httponly=True, secure=secure, samesite="Lax", max_age=settings.ACCESS_TOKEN_MINUTES * 60, path="/")
    response.set_cookie("nagar_refresh_token", refresh, httponly=True, secure=secure, samesite="Lax", max_age=settings.REFRESH_TOKEN_DAYS * 86400, path="/api/v1/auth")
    import secrets

    response.set_cookie("nagar_csrf_token", secrets.token_urlsafe(32), httponly=False, secure=secure, samesite="Lax", max_age=settings.ACCESS_TOKEN_MINUTES * 60, path="/")


def clear_auth_cookies(response):
    response.delete_cookie("nagar_access_token", path="/")
    response.delete_cookie("nagar_refresh_token", path="/api/v1/auth")
    response.delete_cookie("nagar_csrf_token", path="/")


class RolesView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response(RoleSerializer(Role.objects.order_by("role_name"), many=True).data)


class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                user = create_user(**{key: serializer.validated_data.get(key) for key in ("full_name", "email", "password", "phone", "role")}, account_status="active")
                access, refresh = issue_tokens(user)
                audit(user, "register", "user", request)
        except ValueError as error:
            return Response({"detail": str(error)}, status=409)
        response = Response(UserReadSerializer(user).data, status=status.HTTP_201_CREATED)
        set_auth_cookies(response, access, refresh)
        return response


class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user = User.objects.select_related("role").get(email=serializer.validated_data["email"].strip().lower())
        except User.DoesNotExist:
            return Response({"detail": "Invalid email or password"}, status=401)
        if not verify_password(serializer.validated_data["password"], user.password_hash):
            return Response({"detail": "Invalid email or password"}, status=401)
        if user.account_status != "active":
            return Response({"detail": f"Account is {user.account_status}; approval is required before login"}, status=403)
        user.last_login = datetime.now(timezone.utc)
        user.save(update_fields=["last_login"])
        access, refresh = issue_tokens(user)
        audit(user, "login", "session", request)
        response = Response({"access_token": access, "refresh_token": refresh, "token_type": "bearer", "user": UserReadSerializer(user).data})
        set_auth_cookies(response, access, refresh)
        return response


class RefreshView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RefreshSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        raw_refresh = serializer.validated_data.get("refresh_token") or request.COOKIES.get("nagar_refresh_token")
        if not raw_refresh:
            return Response({"detail": "Refresh token is required"}, status=401)
        try:
            token = RefreshToken.objects.select_related("user__role").get(token_hash=token_hash(raw_refresh))
        except RefreshToken.DoesNotExist:
            return Response({"detail": "Invalid or expired refresh token"}, status=401)
        now = datetime.now(timezone.utc)
        if token.revoked_at or token.expires_at <= now:
            return Response({"detail": "Invalid or expired refresh token"}, status=401)
        if token.user.account_status != "active":
            return Response({"detail": "Account is not active"}, status=403)
        token.revoked_at = now
        token.save(update_fields=["revoked_at"])
        access, refresh = issue_tokens(token.user)
        response = Response({"access_token": access, "refresh_token": refresh, "token_type": "bearer", "user": UserReadSerializer(token.user).data})
        set_auth_cookies(response, access, refresh)
        return response


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        raw_refresh = request.data.get("refresh_token") or request.COOKIES.get("nagar_refresh_token")
        if raw_refresh:
            RefreshToken.objects.filter(user=request.user, token_hash=token_hash(raw_refresh), revoked_at__isnull=True).update(revoked_at=datetime.now(timezone.utc))
        response = Response({"status": "ok"})
        clear_auth_cookies(response)
        return response


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserReadSerializer(request.user).data)


def privileged(user):
    return role_name(user) in {"Super Admin", "Municipal Admin"}


class UserListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not privileged(request.user):
            return Response({"detail": "Insufficient permissions"}, status=403)
        query = User.objects.select_related("role").order_by("-created_at")
        search = request.query_params.get("search", "")
        if search:
            from django.db.models import Q

            query = query.filter(Q(full_name__icontains=search) | Q(email__icontains=search))
        if request.query_params.get("account_status"):
            query = query.filter(account_status=request.query_params["account_status"])
        if request.query_params.get("role"):
            query = query.filter(role__role_name=request.query_params["role"])
        try:
            limit = min(int(request.query_params.get("limit", "50")), 100)
            offset = int(request.query_params.get("offset", "0"))
        except ValueError:
            return Response({"detail": "limit and offset must be integers"}, status=422)
        return Response(UserReadSerializer(query[offset:offset + limit], many=True).data)

    def post(self, request):
        if not privileged(request.user):
            return Response({"detail": "Insufficient permissions"}, status=403)
        serializer = RegisterSerializer(data={**request.data, "terms_accepted": True})
        serializer.is_valid(raise_exception=True)
        role = serializer.validated_data["role"]
        if role == "Super Admin" and role_name(request.user) != "Super Admin":
            return Response({"detail": "Only Super Admin can create Super Admin accounts"}, status=403)
        try:
            managed = create_user(full_name=serializer.validated_data["full_name"], email=serializer.validated_data["email"], password=serializer.validated_data["password"], role=role, phone=serializer.validated_data.get("phone"), account_status="pending")
        except ValueError as error:
            return Response({"detail": str(error)}, status=409)
        audit(request.user, "create_managed_user", f"user:{managed.id}", request)
        return Response(UserReadSerializer(managed).data, status=201)


class UserStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, user_id):
        if not privileged(request.user):
            return Response({"detail": "Insufficient permissions"}, status=403)
        target = User.objects.select_related("role").filter(id=user_id).first()
        if target is None:
            return Response({"detail": "User not found"}, status=404)
        if target.role.role_name == "Super Admin" and role_name(request.user) != "Super Admin":
            return Response({"detail": "Municipal Admin cannot modify Super Admin accounts"}, status=403)
        serializer = UserStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        target.account_status = "active" if serializer.validated_data["account_status"] == "approved" else serializer.validated_data["account_status"]
        target.save(update_fields=["account_status", "updated_at"])
        audit(request.user, "update_user_status", f"user:{target.id}", request)
        return Response(UserReadSerializer(target).data)


class UserRoleView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, user_id):
        if role_name(request.user) != "Super Admin":
            return Response({"detail": "Only Super Admin can assign roles"}, status=403)
        target = User.objects.select_related("role").filter(id=user_id).first()
        serializer = RoleUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_role = Role.objects.filter(role_name=serializer.validated_data["role"]).first()
        if target is None or new_role is None:
            return Response({"detail": "User or role not found"}, status=404)
        target.role = new_role
        target.save(update_fields=["role", "updated_at"])
        audit(request.user, "update_user_role", f"user:{target.id}", request)
        return Response(UserReadSerializer(target).data)


def invitation_dict(item):
    return {"id": item.id, "email": item.email, "role": item.role.role_name, "expires_at": item.expires_at, "used_at": item.used_at, "revoked_at": item.revoked_at, "created_at": item.created_at}


class InvitationCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if role_name(request.user) not in {"Super Admin", "Municipal Admin"}:
            return Response({"detail": "Insufficient permissions"}, status=403)
        return Response([invitation_dict(row) for row in Invitation.objects.select_related("role").order_by("-created_at")[:100]])

    def post(self, request):
        serializer = InvitationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        actor = role_name(request.user)
        role = serializer.validated_data["role"]
        if actor not in {"Super Admin", "Municipal Admin"} or (role == "Super Admin" and actor != "Super Admin") or role == "Citizen":
            return Response({"detail": "You are not authorized to invite this role"}, status=403)
        role_row = Role.objects.filter(role_name=role).first()
        if role_row is None:
            return Response({"detail": "Invitations are only for administrative roles"}, status=422)
        now = datetime.now(timezone.utc)
        raw = secrets.token_urlsafe(48)
        invitation = Invitation.objects.create(id=str(uuid4()), email=serializer.validated_data["email"].strip().lower(), role=role_row, token_hash=token_hash(raw), expires_at=now.replace(microsecond=0) + __import__("datetime").timedelta(hours=serializer.validated_data["expires_in_hours"]), invited_by=request.user, created_at=now)
        audit(request.user, "invitation_created", f"invitation:{invitation.id}", request)
        # Email delivery remains optional in the local/demo configuration.
        return Response(invitation_dict(invitation), status=201)


class InvitationListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if role_name(request.user) not in {"Super Admin", "Municipal Admin"}:
            return Response({"detail": "Insufficient permissions"}, status=403)
        return Response([invitation_dict(row) for row in Invitation.objects.select_related("role").order_by("-created_at")[:100]])


class InvitationRevokeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, invitation_id):
        if role_name(request.user) not in {"Super Admin", "Municipal Admin"}:
            return Response({"detail": "Insufficient permissions"}, status=403)
        invitation = Invitation.objects.filter(id=invitation_id).first()
        if invitation is None:
            return Response({"detail": "Invitation not found"}, status=404)
        invitation.revoked_at = datetime.now(timezone.utc)
        invitation.save(update_fields=["revoked_at"])
        audit(request.user, "invitation_revoked", f"invitation:{invitation.id}", request)
        return Response({"status": "revoked"})


class InvitedRegistrationView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = InvitationRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if serializer.validated_data["password"] != serializer.validated_data["confirm_password"] or not serializer.validated_data["terms_accepted"]:
            return Response({"detail": "Registration details are invalid"}, status=422)
        invitation = Invitation.objects.select_related("role").filter(token_hash=token_hash(serializer.validated_data["token"])).first()
        now = datetime.now(timezone.utc)
        if invitation is None or invitation.used_at or invitation.revoked_at or invitation.expires_at <= now:
            return Response({"detail": "Invitation is invalid or expired"}, status=400)
        try:
            user = create_user(full_name=serializer.validated_data["full_name"], email=invitation.email, password=serializer.validated_data["password"], role=invitation.role.role_name, phone=serializer.validated_data.get("phone"), account_status="active")
        except ValueError as error:
            return Response({"detail": str(error)}, status=409)
        invitation.used_at = now
        invitation.save(update_fields=["used_at"])
        audit(user, "invitation_accepted", f"invitation:{invitation.id}", request)
        return Response(UserReadSerializer(user).data, status=201)


class ForgotPasswordView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = User.objects.filter(email=serializer.validated_data["email"].strip().lower()).first()
        if user:
            PasswordResetToken.objects.create(id=str(uuid4()), user=user, token_hash=token_hash(secrets.token_urlsafe(48)), expires_at=datetime.now(timezone.utc) + __import__("datetime").timedelta(minutes=30), created_at=datetime.now(timezone.utc))
        return Response({"message": "If that email is registered, password reset instructions have been sent."})


class ResetPasswordView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if serializer.validated_data["password"] != serializer.validated_data["confirm_password"]:
            return Response({"detail": "Passwords do not match"}, status=422)
        record = PasswordResetToken.objects.select_related("user").filter(token_hash=token_hash(serializer.validated_data["token"]), used_at__isnull=True).first()
        if record is None or record.expires_at <= datetime.now(timezone.utc):
            return Response({"detail": "Reset token is invalid or expired"}, status=400)
        record.user.password_hash = hash_password(serializer.validated_data["password"])
        record.user.save(update_fields=["password_hash", "updated_at"])
        record.used_at = datetime.now(timezone.utc)
        record.save(update_fields=["used_at"])
        audit(record.user, "password_reset_completed", "password", request)
        return Response({"message": "Password updated successfully."})
