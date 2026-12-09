from rest_framework import serializers

from .models import Role, User


class RegisterSerializer(serializers.Serializer):
    full_name = serializers.CharField(min_length=2, max_length=160)
    email = serializers.EmailField(max_length=255)
    phone = serializers.CharField(max_length=30, required=False, allow_null=True, allow_blank=True)
    password = serializers.CharField(min_length=8, max_length=128, write_only=True)
    confirm_password = serializers.CharField(min_length=8, max_length=128, write_only=True)
    role = serializers.CharField(default="Citizen")
    terms_accepted = serializers.BooleanField(default=False)

    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError("Passwords do not match")
        if not attrs["terms_accepted"]:
            raise serializers.ValidationError("Terms and conditions must be accepted")
        if attrs["role"] != "Citizen":
            raise serializers.ValidationError("Privileged accounts require an invitation or administrator approval")
        attrs["full_name"] = attrs["full_name"].strip()
        attrs["email"] = attrs["email"].strip().lower()
        return attrs


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()
    remember_me = serializers.BooleanField(default=False)


class RefreshSerializer(serializers.Serializer):
    refresh_token = serializers.CharField(min_length=20, required=False)


class UserReadSerializer(serializers.ModelSerializer):
    role = serializers.CharField(source="role.role_name", read_only=True)

    class Meta:
        model = User
        fields = ("id", "full_name", "email", "phone", "role", "account_status", "created_at", "last_login")


class RoleSerializer(serializers.ModelSerializer):
    public_registration = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = ("role", "description", "public_registration")

    role = serializers.CharField(source="role_name")

    def get_public_registration(self, obj):
        return obj.role_name == "Citizen"


class UserStatusSerializer(serializers.Serializer):
    account_status = serializers.ChoiceField(choices=("active", "inactive", "approved", "rejected", "pending"))


class RoleUpdateSerializer(serializers.Serializer):
    role = serializers.CharField()


class InvitationCreateSerializer(serializers.Serializer):
    email = serializers.EmailField()
    role = serializers.CharField()
    expires_in_hours = serializers.IntegerField(default=72, min_value=1, max_value=720)


class InvitationSerializer(serializers.Serializer):
    id = serializers.CharField()
    email = serializers.EmailField()
    role = serializers.CharField()
    expires_at = serializers.DateTimeField()
    used_at = serializers.DateTimeField(allow_null=True)
    revoked_at = serializers.DateTimeField(allow_null=True)
    created_at = serializers.DateTimeField(allow_null=True)


class InvitationRegistrationSerializer(serializers.Serializer):
    token = serializers.CharField(min_length=20)
    full_name = serializers.CharField(min_length=2, max_length=160)
    phone = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    password = serializers.CharField(min_length=8, max_length=128, write_only=True)
    confirm_password = serializers.CharField(min_length=8, max_length=128, write_only=True)
    terms_accepted = serializers.BooleanField(default=False)


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField(min_length=20)
    password = serializers.CharField(min_length=8, max_length=128, write_only=True)
    confirm_password = serializers.CharField(min_length=8, max_length=128, write_only=True)
