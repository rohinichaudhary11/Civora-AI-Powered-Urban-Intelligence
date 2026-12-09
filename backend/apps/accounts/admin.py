from django.contrib import admin

from .models import Invitation, Role, User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("email", "full_name", "role", "account_status", "created_at", "last_login")
    list_filter = ("account_status", "role")
    search_fields = ("email", "full_name")


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("role_name", "description")
    search_fields = ("role_name",)


@admin.register(Invitation)
class InvitationAdmin(admin.ModelAdmin):
    list_display = ("email", "role", "expires_at", "used_at", "revoked_at")
    list_filter = ("role",)
    search_fields = ("email",)
