import jwt
from django.conf import settings
from rest_framework import authentication, exceptions

from .models import User


class ExistingJWTAuthentication(authentication.BaseAuthentication):
    """Accept bearer tokens and access-token cookies used by the web client."""

    keyword = "Bearer"

    def authenticate(self, request):
        raw_token = None
        header = request.headers.get("Authorization", "")
        if header:
            scheme, _, value = header.partition(" ")
            if scheme.lower() == self.keyword.lower() and value:
                raw_token = value
        if raw_token is None:
            raw_token = request.COOKIES.get("nagar_access_token")
        if not raw_token:
            return None
        try:
            payload = jwt.decode(raw_token, settings.AUTH_SECRET, algorithms=["HS256"])
            if payload.get("typ") != "access" or not payload.get("sub"):
                raise ValueError
        except (jwt.InvalidTokenError, ValueError) as error:
            raise exceptions.AuthenticationFailed("Invalid or expired access token") from error
        try:
            user = User.objects.get(pk=payload["sub"])
        except User.DoesNotExist as error:
            raise exceptions.AuthenticationFailed("Invalid or expired access token") from error
        if user.account_status != "active":
            raise exceptions.AuthenticationFailed("Account is not active")
        return user, raw_token
