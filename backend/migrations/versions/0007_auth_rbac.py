"""authentication, roles, permissions and audit trail"""
from alembic import op
import sqlalchemy as sa

revision = "0007_auth_rbac"
down_revision = "0006_agentic_rpa"
branch_labels = None
depends_on = None

ROLE_ROWS = [
    ("role-super-admin", "Super Admin", "Complete system access"),
    ("role-municipal-admin", "Municipal Admin", "City-wide governance access"),
    ("role-ward-officer", "Ward Officer", "Assigned ward operations"),
    ("role-field-staff", "Field Staff", "Assigned incident execution"),
    ("role-urban-planner", "Urban Planner", "GIS and planning analytics"),
    ("role-data-analyst", "Data Analyst", "Data and knowledge analytics"),
    ("role-citizen", "Citizen", "Personal citizen services"),
]

def upgrade() -> None:
    op.create_table("organisations", sa.Column("id", sa.String(36), primary_key=True), sa.Column("organisation_name", sa.String(160), nullable=False, unique=True), sa.Column("organisation_type", sa.String(80), nullable=False))
    op.create_index("ix_organisations_organisation_name", "organisations", ["organisation_name"])
    op.create_table("departments", sa.Column("id", sa.String(36), primary_key=True), sa.Column("department_name", sa.String(120), nullable=False), sa.Column("organisation_id", sa.String(36), sa.ForeignKey("organisations.id", ondelete="SET NULL")))
    op.create_index("ix_departments_department_name", "departments", ["department_name"])
    op.create_table("cities", sa.Column("id", sa.String(36), primary_key=True), sa.Column("city_name", sa.String(100), nullable=False, unique=True), sa.Column("state", sa.String(100), nullable=False))
    op.create_index("ix_cities_city_name", "cities", ["city_name"])
    op.create_table("wards", sa.Column("id", sa.String(36), primary_key=True), sa.Column("ward_number", sa.String(30), nullable=False), sa.Column("ward_name", sa.String(100), nullable=False), sa.Column("city_id", sa.String(36), sa.ForeignKey("cities.id", ondelete="CASCADE"), nullable=False))
    op.create_index("ix_wards_ward_number", "wards", ["ward_number"])
    op.create_index("ix_wards_city_id", "wards", ["city_id"])
    op.create_table("roles", sa.Column("id", sa.String(36), primary_key=True), sa.Column("role_name", sa.String(40), nullable=False, unique=True), sa.Column("description", sa.Text(), nullable=False))
    op.create_index("ix_roles_role_name", "roles", ["role_name"])
    op.create_table("permissions", sa.Column("id", sa.String(36), primary_key=True), sa.Column("permission_name", sa.String(80), nullable=False, unique=True), sa.Column("description", sa.Text(), nullable=False))
    op.create_index("ix_permissions_permission_name", "permissions", ["permission_name"])
    op.create_table("role_permissions", sa.Column("role_id", sa.String(36), sa.ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True), sa.Column("permission_id", sa.String(36), sa.ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True))
    op.create_table("users", sa.Column("id", sa.String(36), primary_key=True), sa.Column("full_name", sa.String(160), nullable=False), sa.Column("email", sa.String(255), nullable=False, unique=True), sa.Column("phone", sa.String(30)), sa.Column("password_hash", sa.String(255), nullable=False), sa.Column("role_id", sa.String(36), sa.ForeignKey("roles.id"), nullable=False), sa.Column("organisation_id", sa.String(36), sa.ForeignKey("organisations.id", ondelete="SET NULL")), sa.Column("department_id", sa.String(36), sa.ForeignKey("departments.id", ondelete="SET NULL")), sa.Column("city_id", sa.String(36), sa.ForeignKey("cities.id", ondelete="SET NULL")), sa.Column("ward_id", sa.String(36), sa.ForeignKey("wards.id", ondelete="SET NULL")), sa.Column("account_status", sa.String(30), nullable=False, server_default="pending"), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.Column("last_login", sa.DateTime(timezone=True)))
    op.create_index("ix_users_email", "users", ["email"])
    op.create_index("ix_users_role_id", "users", ["role_id"])
    op.create_index("ix_users_account_status", "users", ["account_status"])
    op.create_table("refresh_tokens", sa.Column("id", sa.String(36), primary_key=True), sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False), sa.Column("token_hash", sa.String(64), nullable=False, unique=True), sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False), sa.Column("revoked_at", sa.DateTime(timezone=True)), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_index("ix_refresh_tokens_user_id", "refresh_tokens", ["user_id"])
    op.create_index("ix_refresh_tokens_token_hash", "refresh_tokens", ["token_hash"])
    op.create_index("ix_refresh_tokens_expires_at", "refresh_tokens", ["expires_at"])
    op.create_table("audit_logs", sa.Column("id", sa.String(36), primary_key=True), sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="SET NULL")), sa.Column("action", sa.String(100), nullable=False), sa.Column("resource", sa.String(160), nullable=False), sa.Column("ip_address", sa.String(64)), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_index("ix_audit_logs_user_id", "audit_logs", ["user_id"])
    op.create_index("ix_audit_logs_action", "audit_logs", ["action"])
    op.create_index("ix_audit_logs_created_at", "audit_logs", ["created_at"])
    op.bulk_insert(sa.table("roles", sa.column("id", sa.String), sa.column("role_name", sa.String), sa.column("description", sa.Text)), [{"id": rid, "role_name": name, "description": desc} for rid, name, desc in ROLE_ROWS])
    op.bulk_insert(sa.table("cities", sa.column("id", sa.String), sa.column("city_name", sa.String), sa.column("state", sa.String)), [{"id": "city-meerut", "city_name": "Meerut", "state": "Uttar Pradesh"}])

def downgrade() -> None:
    op.drop_table("audit_logs")
    op.drop_table("refresh_tokens")
    op.drop_table("users")
    op.drop_table("role_permissions")
    op.drop_table("permissions")
    op.drop_table("roles")
    op.drop_table("wards")
    op.drop_table("cities")
    op.drop_table("departments")
    op.drop_table("organisations")
