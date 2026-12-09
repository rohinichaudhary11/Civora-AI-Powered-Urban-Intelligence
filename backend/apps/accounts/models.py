from django.db import models

from apps.core.models import City, Department, Organisation, Ward


class Role(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    role_name = models.CharField(max_length=40, unique=True)
    description = models.TextField()

    class Meta:
        managed = False
        db_table = "roles"


class Permission(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    permission_name = models.CharField(max_length=80, unique=True)
    description = models.TextField()

    class Meta:
        managed = False
        db_table = "permissions"


class RolePermission(models.Model):
    role = models.ForeignKey(Role, db_column="role_id", on_delete=models.CASCADE, primary_key=True)
    permission = models.ForeignKey(Permission, db_column="permission_id", on_delete=models.CASCADE)

    class Meta:
        managed = False
        db_table = "role_permissions"
        unique_together = (("role", "permission"),)


class User(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    full_name = models.CharField(max_length=160)
    email = models.EmailField(max_length=255, unique=True)
    phone = models.CharField(max_length=30, null=True)
    password_hash = models.CharField(max_length=255)
    role = models.ForeignKey(Role, db_column="role_id", on_delete=models.PROTECT, related_name="users")
    organisation = models.ForeignKey(Organisation, db_column="organisation_id", null=True, on_delete=models.SET_NULL)
    department = models.ForeignKey(Department, db_column="department_id", null=True, on_delete=models.SET_NULL)
    city = models.ForeignKey(City, db_column="city_id", null=True, on_delete=models.SET_NULL)
    ward = models.ForeignKey(Ward, db_column="ward_id", null=True, on_delete=models.SET_NULL)
    account_status = models.CharField(max_length=30, default="pending")
    created_at = models.DateTimeField(null=True)
    updated_at = models.DateTimeField(null=True)
    last_login = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "users"

    @property
    def is_authenticated(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def get_username(self):
        return self.email


class RefreshToken(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    user = models.ForeignKey(User, db_column="user_id", on_delete=models.CASCADE, related_name="refresh_tokens")
    token_hash = models.CharField(max_length=64, unique=True)
    expires_at = models.DateTimeField()
    revoked_at = models.DateTimeField(null=True)
    created_at = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "refresh_tokens"


class AuditLog(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    user = models.ForeignKey(User, db_column="user_id", null=True, on_delete=models.SET_NULL, related_name="audit_logs")
    action = models.CharField(max_length=100)
    resource = models.CharField(max_length=160)
    ip_address = models.CharField(max_length=64, null=True)
    created_at = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "audit_logs"


class Invitation(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    email = models.EmailField(max_length=255)
    role = models.ForeignKey(Role, db_column="role_id", on_delete=models.PROTECT)
    token_hash = models.CharField(max_length=64, unique=True)
    expires_at = models.DateTimeField()
    invited_by = models.ForeignKey(User, db_column="invited_by", on_delete=models.PROTECT, related_name="invitations")
    used_at = models.DateTimeField(null=True)
    revoked_at = models.DateTimeField(null=True)
    created_at = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "user_invitations"


class PasswordResetToken(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    user = models.ForeignKey(User, db_column="user_id", on_delete=models.CASCADE, related_name="password_reset_tokens")
    token_hash = models.CharField(max_length=64, unique=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True)
    created_at = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "password_reset_tokens"
