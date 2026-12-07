import math
from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


INCIDENT_CATEGORIES = frozenset({
    "Waterlogging",
    "Road Damage",
    "Garbage Accumulation",
    "Drainage Blockage",
    "Tree Fall",
    "Public Transport Disruption",
    "Other",
})
INCIDENT_SEVERITIES = frozenset({"Low", "Medium", "High", "Critical"})
INCIDENT_STATUSES = frozenset({
    "New",
    "AI Analysed",
    "Under Investigation",
    "Assigned",
    "In Progress",
    "Resolved",
})


def _required_text(value: Any, field_name: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string")
    value = value.strip()
    if not value:
        raise ValueError(f"{field_name} must not be empty")
    return value


class IncidentCreate(BaseModel):
    """Validated write model for incident ingestion."""

    incident_id: str = Field(min_length=1, max_length=32)
    title: str = Field(min_length=3, max_length=180)
    description: str = Field(min_length=10, max_length=5000)
    incident_type: str = Field(max_length=40)
    state: str = Field(default="Uttar Pradesh", min_length=2, max_length=80)
    district: str = Field(default="Meerut", min_length=2, max_length=80)
    city: str = Field(default="Meerut", min_length=2, max_length=80)
    locality: str = Field(min_length=2, max_length=100)
    pincode: str = Field(pattern=r"^\d{6}$")
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    reported_at: datetime
    severity: str
    status: str = "New"
    source: str = Field(default="API", min_length=2, max_length=50)
    confidence: float = Field(default=1, ge=0, le=1)
    department: str = Field(default="Municipal Corporation", min_length=2, max_length=80)
    rainfall_mm: float = Field(default=0, ge=0)
    is_synthetic: bool = False

    @field_validator("incident_id", "title", "description", "state", "district", "city", "locality", "source", "department", mode="before")
    @classmethod
    def strip_text(cls, value: Any, info) -> str:
        return _required_text(value, info.field_name)

    @field_validator("incident_type", "severity", "status", mode="before")
    @classmethod
    def validate_enum_text(cls, value: Any, info) -> str:
        return _required_text(value, info.field_name)

    @field_validator("incident_type")
    @classmethod
    def validate_category(cls, value: str) -> str:
        if value not in INCIDENT_CATEGORIES:
            choices = ", ".join(sorted(INCIDENT_CATEGORIES))
            raise ValueError(f"incident_type must be one of: {choices}")
        return value

    @field_validator("severity")
    @classmethod
    def validate_severity(cls, value: str) -> str:
        if value not in INCIDENT_SEVERITIES:
            raise ValueError(f"severity must be one of: {', '.join(sorted(INCIDENT_SEVERITIES))}")
        return value

    @field_validator("status")
    @classmethod
    def validate_status(cls, value: str) -> str:
        if value not in INCIDENT_STATUSES:
            raise ValueError(f"status must be one of: {', '.join(sorted(INCIDENT_STATUSES))}")
        return value

    @field_validator("latitude", "longitude", "confidence", "rainfall_mm")
    @classmethod
    def validate_finite_number(cls, value: float) -> float:
        if not math.isfinite(value):
            raise ValueError("must be a finite number")
        return value

    @field_validator("reported_at")
    @classmethod
    def validate_reported_at(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("reported_at must include a timezone offset")
        if value > datetime.now(timezone.utc):
            raise ValueError("reported_at cannot be in the future")
        return value

class IncidentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    incident_id: str
    title: str
    description: str
    incident_type: str
    state: str
    district: str
    city: str
    locality: str
    pincode: str
    latitude: float
    longitude: float
    reported_at: datetime
    severity: str
    status: str
    source: str
    confidence: float = Field(ge=0, le=1)
    department: str
    rainfall_mm: float
    duplicate_group_id: str | None
    is_synthetic: bool

class IncidentList(BaseModel):
    items: list[IncidentRead]
    total: int
    page: int
    page_size: int
    total_pages: int

class DashboardSummary(BaseModel):
    city: str
    active_incidents: int
    critical_incidents: int
    affected_locations: int
    high_risk_zones: int
    pending_actions: int
    synthetic_data: bool

class TrendPoint(BaseModel):
    date: str
    count: int

class DataSourceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    key: str
    name: str
    category: str
    status: str
    integration_method: str
    source_url: str | None
    attribution: str | None
    record_count: int
    freshness: str
    last_sync_at: datetime | None
    enabled: bool
    is_synthetic: bool

class DataSyncLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    status: str
    records_seen: int
    message: str
    started_at: datetime
    completed_at: datetime | None

class MLPredictionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    incident_id: str
    model_name: str
    model_version: str
    predicted_category: str
    confidence: float
    alternatives: list[dict]
    is_synthetic_training: bool
    created_at: datetime

class DuplicateCandidate(BaseModel):
    incident_id: str
    similarity: float
    distance_km: float
    time_gap_hours: float
    same_category: bool
    reason: str

class RiskAssessment(BaseModel):
    risk_category: str
    risk_score: float
    factors: list[dict]
    method: str
    is_synthetic_data: bool

class KnowledgeDocumentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    organisation: str = Field(min_length=2, max_length=120)
    category: str = Field(min_length=2, max_length=80)
    content: str = Field(min_length=20)
    source_url: str | None = None
    verification_status: str = "Unverified"

class KnowledgeDocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    organisation: str
    category: str
    source_url: str | None
    verification_status: str
    is_synthetic: bool
    created_at: datetime

class KnowledgeSearchRequest(BaseModel):
    query: str = Field(min_length=3)
    limit: int = Field(default=5, ge=1, le=10)

class AgentRunRequest(BaseModel):
    incident_id: str | None = None
    workflow: str = Field(default="incident-investigation", min_length=3, max_length=80)
    auto_approve: bool = False

class ApprovalDecision(BaseModel):
    approved: bool
    decided_by: str = Field(default="operator", min_length=2, max_length=80)
    note: str = Field(default="", max_length=500)

class AgentRunRead(BaseModel):
    id: str
    workflow: str
    status: str
    requires_approval: bool
    input_payload: dict
    output_payload: dict
    created_at: datetime
    completed_at: datetime | None

class AgentLogRead(BaseModel):
    node_name: str
    status: str
    message: str
    details: dict
    created_at: datetime

class PortalActionRequest(BaseModel):
    incident_id: str
    action_type: str = Field(default="create-work-order", min_length=3, max_length=80)
    payload: dict = Field(default_factory=dict)

class PortalActionRead(BaseModel):
    id: str
    incident_id: str | None
    action_type: str
    portal_reference: str
    status: str
    payload: dict
    created_at: datetime

class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    email: str = Field(min_length=5, max_length=255)
    phone: str | None = Field(default=None, max_length=30)
    password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(min_length=8, max_length=128)
    organisation: str | None = Field(default=None, max_length=160)
    city: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    department: str | None = Field(default=None, max_length=120)
    designation: str | None = Field(default=None, max_length=120)
    ward: str | None = Field(default=None, max_length=30)
    administrative_region: str | None = Field(default=None, max_length=120)
    role: str = "Citizen"
    terms_accepted: bool = False

class LoginRequest(BaseModel):
    email: str
    password: str
    remember_me: bool = False

class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=20)

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: dict

class UserRead(BaseModel):
    id: str
    full_name: str
    email: str
    phone: str | None
    role: str
    account_status: str
    created_at: datetime
    last_login: datetime | None

class UserStatusUpdate(BaseModel):
    account_status: str = Field(pattern="^(active|inactive|approved|rejected|pending)$")

class RoleUpdate(BaseModel):
    role: str

class InvitationCreate(BaseModel):
    email: str
    role: str
    expires_in_hours: int = Field(default=72, ge=1, le=720)

class InvitationRead(BaseModel):
    id: str
    email: str
    role: str
    expires_at: datetime
    used_at: datetime | None
    revoked_at: datetime | None
    created_at: datetime

class InvitationRegistration(BaseModel):
    token: str = Field(min_length=20)
    full_name: str = Field(min_length=2, max_length=160)
    phone: str | None = None
    password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(min_length=8, max_length=128)
    terms_accepted: bool = False

class PasswordResetRequest(BaseModel):
    email: str

class PasswordResetConfirm(BaseModel):
    token: str = Field(min_length=20)
    password: str = Field(min_length=8, max_length=128)
    confirm_password: str = Field(min_length=8, max_length=128)

class ComplaintRead(BaseModel):
    id: str
    complaint_number: str
    category: str
    description: str
    latitude: float | None
    longitude: float | None
    status: str
    created_at: datetime
    updated_at: datetime

class ComplaintStatusUpdate(BaseModel):
    status: str = Field(pattern="^(Submitted|Under Review|Assigned|In Progress|Resolved|Rejected)$")
    internal_remarks: str | None = Field(default=None, max_length=2000)
