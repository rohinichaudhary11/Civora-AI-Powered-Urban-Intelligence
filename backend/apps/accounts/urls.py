from django.urls import path

from .views import ForgotPasswordView, InvitationCreateView, InvitationRevokeView, InvitedRegistrationView, LoginView, LogoutView, MeView, RefreshView, RegisterView, ResetPasswordView, RolesView, UserListView, UserRoleView, UserStatusView

urlpatterns = [
    path("roles", RolesView.as_view(), name="roles"),
    path("register", RegisterView.as_view(), name="register"),
    path("login", LoginView.as_view(), name="login"),
    path("refresh", RefreshView.as_view(), name="refresh"),
    path("logout", LogoutView.as_view(), name="logout"),
    path("me", MeView.as_view(), name="me"),
    path("users", UserListView.as_view(), name="users"),
    path("users/<str:user_id>/status", UserStatusView.as_view(), name="user-status"),
    path("users/<str:user_id>/role", UserRoleView.as_view(), name="user-role"),
    path("invitations", InvitationCreateView.as_view(), name="invitations"),
    path("invitations/<str:invitation_id>/revoke", InvitationRevokeView.as_view(), name="invitation-revoke"),
    path("register/invited", InvitedRegistrationView.as_view(), name="invited-registration"),
    path("password/forgot", ForgotPasswordView.as_view(), name="forgot-password"),
    path("password/reset", ResetPasswordView.as_view(), name="reset-password"),
]
