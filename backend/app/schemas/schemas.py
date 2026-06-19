# ═══════════════════════════════════════════════════════════
# Dell Compatibility Engine — Pydantic Schemas
# ═══════════════════════════════════════════════════════════

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ─── Base ─────────────────────────────────────────────────

class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TimestampMixin(BaseSchema):
    created_at: datetime
    updated_at: datetime | None = None


# ─── Auth ─────────────────────────────────────────────────

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str = Field(min_length=1, max_length=255)
    role: str = "viewer"


class UserResponse(BaseSchema, TimestampMixin):
    id: UUID
    email: str
    full_name: str
    role: str
    is_active: bool
    last_login: datetime | None = None
    avatar_url: str | None = None


# ─── Devices ──────────────────────────────────────────────

class DeviceCreate(BaseModel):
    asset_tag: str | None = None
    hostname: str | None = None
    device_model: str
    device_family: str | None = None
    manufacturer: str = "Dell"
    serial_number: str | None = None
    location: str | None = None
    department: str | None = None
    owner: str | None = None
    tags: list[str] = []
    metadata: dict[str, Any] = {}


class DeviceUpdate(BaseModel):
    hostname: str | None = None
    location: str | None = None
    department: str | None = None
    owner: str | None = None
    status: str | None = None
    tags: list[str] | None = None


class DeviceResponse(BaseSchema, TimestampMixin):
    id: UUID
    asset_tag: str | None
    hostname: str | None
    device_model: str
    device_family: str | None
    manufacturer: str
    serial_number: str | None
    location: str | None
    department: str | None
    owner: str | None
    status: str
    compliance_status: str
    compliance_score: float
    last_scanned: datetime | None
    tags: list[str]


class DeviceStateCreate(BaseModel):
    device_id: UUID
    bios_version: str | None = None
    bios_vendor: str | None = None
    firmware_version: str | None = None
    os_name: str | None = None
    os_version: str | None = None
    os_build: str | None = None
    driver_versions: dict[str, str] = {}
    installed_patches: list[dict[str, Any]] = []
    installed_applications: list[dict[str, Any]] = []
    hardware_config: dict[str, Any] = {}
    security_config: dict[str, Any] = {}


class DeviceStateResponse(BaseSchema):
    id: UUID
    device_id: UUID
    bios_version: str | None
    bios_vendor: str | None
    firmware_version: str | None
    os_name: str | None
    os_version: str | None
    os_build: str | None
    driver_versions: dict[str, str]
    installed_patches: list[dict[str, Any]]
    installed_applications: list[dict[str, Any]]
    hardware_config: dict[str, Any]
    security_config: dict[str, Any]
    is_current: bool
    captured_at: datetime


# ─── Documents ────────────────────────────────────────────

class DocumentResponse(BaseSchema, TimestampMixin):
    id: UUID
    filename: str
    original_filename: str
    file_size: int
    mime_type: str | None
    status: str
    page_count: int | None
    doc_type: str | None
    extraction_summary: dict[str, Any]
    parsed_at: datetime | None
    extracted_at: datetime | None


class DocumentUploadResponse(BaseModel):
    id: UUID
    filename: str
    status: str
    message: str


# ─── Compatibility Rules ─────────────────────────────────

class CompatibilityRuleCreate(BaseModel):
    source_component: str
    source_version: str | None = None
    source_type: str
    relationship: str
    target_component: str
    target_version: str | None = None
    target_version_min: str | None = None
    target_version_max: str | None = None
    target_type: str
    condition_expression: str | None = None
    severity: str = "medium"
    confidence: float = 0.0
    extracted_text: str | None = None
    ai_reasoning: str | None = None


class CompatibilityRuleResponse(BaseSchema, TimestampMixin):
    id: UUID
    rule_id: str
    source_component: str
    source_version: str | None
    source_type: str
    relationship: str
    target_component: str
    target_version: str | None
    target_version_min: str | None
    target_version_max: str | None
    target_type: str
    condition_expression: str | None
    severity: str
    confidence: float
    is_active: bool
    extracted_text: str | None
    ai_reasoning: str | None


# ─── Violations ──────────────────────────────────────────

class ViolationResponse(BaseSchema, TimestampMixin):
    id: UUID
    device_id: UUID
    rule_id: UUID
    severity: str
    status: str
    title: str
    description: str | None
    current_value: str | None
    expected_value: str | None
    affected_components: list[dict[str, Any]]
    root_cause: str | None
    business_impact: str | None
    risk_score: float
    detected_at: datetime
    resolved_at: datetime | None


# ─── Remediations ────────────────────────────────────────

class RemediationResponse(BaseSchema, TimestampMixin):
    id: UUID
    violation_id: UUID | None
    device_id: UUID
    status: str
    remediation_type: str
    title: str
    description: str | None
    upgrade_path: list[dict[str, Any]]
    rollback_path: list[dict[str, Any]]
    deployment_steps: list[dict[str, Any]]
    estimated_effort: str | None
    risk_assessment: dict[str, Any]
    ai_confidence: float
    ai_reasoning: str | None


class RemediationRequest(BaseModel):
    device_id: UUID
    violation_ids: list[UUID] = []


# ─── Simulations ─────────────────────────────────────────

class SimulationCreate(BaseModel):
    name: str
    description: str | None = None
    simulation_type: str
    target_changes: dict[str, Any]
    device_ids: list[UUID] = []


class SimulationResponse(BaseSchema, TimestampMixin):
    id: UUID
    name: str
    description: str | None
    simulation_type: str
    status: str
    input_params: dict[str, Any]
    target_changes: dict[str, Any]
    affected_devices: list[dict[str, Any]]
    predicted_conflicts: list[dict[str, Any]]
    predicted_failures: list[dict[str, Any]]
    required_upgrades: list[dict[str, Any]]
    dependency_analysis: dict[str, Any]
    risk_score: float
    risk_summary: str | None
    completed_at: datetime | None


# ─── Compliance Validation ───────────────────────────────

class ValidateRequest(BaseModel):
    device_ids: list[UUID] = []
    validate_all: bool = False


class ValidationResult(BaseModel):
    device_id: UUID
    device_model: str
    compliance_status: str
    compliance_score: float
    violations_count: int
    critical_count: int
    high_count: int
    violations: list[ViolationResponse] = []


class ValidationResponse(BaseModel):
    total_devices: int
    compliant: int
    non_compliant: int
    warnings: int
    results: list[ValidationResult]
    validated_at: datetime


# ─── Knowledge Graph ─────────────────────────────────────

class GraphNode(BaseModel):
    id: str
    label: str
    type: str
    properties: dict[str, Any] = {}


class GraphEdge(BaseModel):
    id: str
    source: str
    target: str
    relationship: str
    properties: dict[str, Any] = {}


class GraphResponse(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    total_nodes: int
    total_edges: int


class GraphBuildRequest(BaseModel):
    document_ids: list[UUID] = []
    rebuild: bool = False


class GraphBuildResponse(BaseModel):
    nodes_created: int
    edges_created: int
    duration_ms: int
    status: str


# ─── Chat ─────────────────────────────────────────────────

class ChatMessage(BaseModel):
    role: str = "user"
    content: str


class ChatRequest(BaseModel):
    message: str
    context: dict[str, Any] = {}
    conversation_id: str | None = None


class ChatResponse(BaseModel):
    response: str
    sources: list[dict[str, Any]] = []
    conversation_id: str
    agent_used: str | None = None


# ─── Dashboard ────────────────────────────────────────────

class DashboardKPIs(BaseModel):
    total_devices: int
    compliant_devices: int
    non_compliant_devices: int
    compliance_percentage: float
    total_violations: int
    critical_violations: int
    high_violations: int
    total_rules: int
    active_rules: int
    documents_processed: int
    risk_score: float
    trend_data: list[dict[str, Any]] = []


class DashboardResponse(BaseModel):
    kpis: DashboardKPIs
    recent_violations: list[ViolationResponse] = []
    compliance_by_family: list[dict[str, Any]] = []
    severity_distribution: dict[str, int] = {}
    agent_activity: list[dict[str, Any]] = []
    updated_at: datetime


# ─── Extraction ──────────────────────────────────────────

class ExtractionRequest(BaseModel):
    document_id: UUID


class ExtractionResponse(BaseModel):
    document_id: UUID
    rules_extracted: int
    rules: list[CompatibilityRuleResponse]
    agent_run_id: UUID
    duration_ms: int


# ─── Pagination ──────────────────────────────────────────

class PaginatedResponse(BaseModel):
    items: list[Any]
    total: int
    page: int
    page_size: int
    total_pages: int


# ─── Common ──────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    version: str
    environment: str
    services: dict[str, str]


class ErrorResponse(BaseModel):
    detail: str
    error_code: str | None = None
    timestamp: datetime
