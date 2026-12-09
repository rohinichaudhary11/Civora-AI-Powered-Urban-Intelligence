import hashlib
from datetime import datetime, timezone

from django.conf import settings
from django.db import transaction
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import RefreshToken, Role, User
from .serializers import LoginSerializer, RefreshSerializer, RegisterSerializer, RoleSerializer, UserReadSerializer
from .services import audit, create_user, issue_tokens, role_name, token_hash, verify_password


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

    def get(self, request):
        return Response(RoleSerializer(Role.objects.order_by("role_name"), many=True).data)


class RegisterView(APIView):
    permission_classes = [AllowAny]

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
