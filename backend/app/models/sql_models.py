# ═══════════════════════════════════════════════════════════
# Dell Compatibility Engine — SQLAlchemy ORM Models
# ═══════════════════════════════════════════════════════════

from __future__ import annotations

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    BigInteger,
)
from sqlalchemy.dialects.postgresql import ARRAY, INET, JSONB, UUID
import sqlalchemy.orm as orm

from app.core.database import Base


# ─── Enums ────────────────────────────────────────────────

class UserRole(str, enum.Enum):
    admin = "admin"
    engineer = "engineer"
    analyst = "analyst"
    viewer = "viewer"


class DeviceStatus(str, enum.Enum):
    active = "active"
    inactive = "inactive"
    decommissioned = "decommissioned"
    maintenance = "maintenance"


class ComplianceStatus(str, enum.Enum):
    compliant = "compliant"
    non_compliant = "non_compliant"
    warning = "warning"
    unknown = "unknown"
    pending = "pending"


class SeverityLevel(str, enum.Enum):
    critical = "critical"
    high = "high"
    medium = "medium"
    low = "low"
    info = "info"


class DocumentStatusEnum(str, enum.Enum):
    uploaded = "uploaded"
    parsing = "parsing"
    parsed = "parsed"
    extracting = "extracting"
    extracted = "extracted"
    failed = "failed"
    archived = "archived"


class AgentStatusEnum(str, enum.Enum):
    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"
    cancelled = "cancelled"


class RuleType(str, enum.Enum):
    requires = "requires"
    compatible_with = "compatible_with"
    conflicts_with = "conflicts_with"
    depends_on = "depends_on"
    supported_by = "supported_by"
    supersedes = "supersedes"


class SimulationStatusEnum(str, enum.Enum):
    draft = "draft"
    running = "running"
    completed = "completed"
    failed = "failed"


class RemediationStatusEnum(str, enum.Enum):
    proposed = "proposed"
    approved = "approved"
    in_progress = "in_progress"
    completed = "completed"
    rejected = "rejected"
    rolled_back = "rolled_back"


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _new_uuid():
    return uuid.uuid4()


# ─── Users ────────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=_new_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(Enum(UserRole, name="user_role", create_type=False), nullable=False, default=UserRole.viewer)
    avatar_url = Column(String(512))
    is_active = Column(Boolean, nullable=False, default=True)
    last_login = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow)

    # Relationships
    documents = orm.relationship("Document", back_populates="uploader")
    agent_runs = orm.relationship("AgentRun", back_populates="triggered_by_user")


# ─── Devices ──────────────────────────────────────────────

class Device(Base):
    __tablename__ = "devices"

    id = Column(UUID(as_uuid=True), primary_key=True, default=_new_uuid)
    asset_tag = Column(String(100), unique=True)
    hostname = Column(String(255))
    device_model = Column(String(255), nullable=False, index=True)
    device_family = Column(String(255), index=True)
    manufacturer = Column(String(255), default="Dell")
    serial_number = Column(String(100))
    location = Column(String(255))
    department = Column(String(255))
    owner = Column(String(255))
    status = Column(Enum(DeviceStatus, name="device_status", create_type=False), nullable=False, default=DeviceStatus.active)
    compliance_status = Column(Enum(ComplianceStatus, name="compliance_status", create_type=False), nullable=False, default=ComplianceStatus.unknown)
    compliance_score = Column(Float, default=0.0)
    last_scanned = Column(DateTime(timezone=True))
    metadata_ = Column("metadata", JSONB, default={})
    tags = Column(ARRAY(Text), default=[])
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow)

    # Relationships
    states = orm.relationship("DeviceState", back_populates="device", cascade="all, delete-orphan")
    violations = orm.relationship("Violation", back_populates="device", cascade="all, delete-orphan")
    remediations =orm.relationship("Remediation", back_populates="device", cascade="all, delete-orphan")


# ─── Device States ────────────────────────────────────────

class DeviceState(Base):
    __tablename__ = "device_states"

    id = Column(UUID(as_uuid=True), primary_key=True, default=_new_uuid)
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False)
    bios_version = Column(String(100))
    bios_vendor = Column(String(255))
    firmware_version = Column(String(100))
    os_name = Column(String(255))
    os_version = Column(String(100))
    os_build = Column(String(100))
    driver_versions = Column(JSONB, default={})
    installed_patches = Column(JSONB, default=[])
    installed_applications = Column(JSONB, default=[])
    hardware_config = Column(JSONB, default={})
    security_config = Column(JSONB, default={})
    is_current = Column(Boolean, nullable=False, default=True)
    captured_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    # Relationships
    device = orm.relationship("Device", back_populates="states")
    violations = orm.relationship("Violation", back_populates="device_state")


# ─── Documents ────────────────────────────────────────────

class Document(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=_new_uuid)
    filename = Column(String(512), nullable=False)
    original_filename = Column(String(512), nullable=False)
    file_path = Column(String(1024), nullable=False)
    file_size = Column(BigInteger, nullable=False)
    mime_type = Column(String(100))
    checksum = Column(String(128))
    status = Column(Enum(DocumentStatusEnum, name="document_status", create_type=False), nullable=False, default=DocumentStatusEnum.uploaded)
    page_count = Column(Integer)
    doc_type = Column(String(100))
    doc_version = Column(String(50))
    source_url = Column(String(1024))
    parsed_content = Column(Text)
    metadata_ = Column("metadata", JSONB, default={})
    extraction_summary = Column(JSONB, default={})
    error_message = Column(Text)
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    parsed_at = Column(DateTime(timezone=True))
    extracted_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow)

    # Relationships
    uploader = orm.relationship("User", back_populates="documents")
    compatibility_rules = orm.relationship("CompatibilityRule", back_populates="source_document")


# ─── Compatibility Rules ─────────────────────────────────

class CompatibilityRule(Base):
    __tablename__ = "compatibility_rules"

    id = Column(UUID(as_uuid=True), primary_key=True, default=_new_uuid)
    rule_id = Column(String(100), unique=True, nullable=False)

    source_component = Column(String(255), nullable=False)
    source_version = Column(String(100))
    source_type = Column(String(100), nullable=False)

    relationship_type = Column(
        Enum(RuleType, name="rule_type", create_type=False),
        nullable=False
    )

    target_component = Column(String(255), nullable=False)
    target_version = Column(String(100))
    target_version_min = Column(String(100))
    target_version_max = Column(String(100))
    target_type = Column(String(100), nullable=False)
    condition_expression = Column(Text)
    severity = Column(Enum(SeverityLevel, name="severity_level", create_type=False), nullable=False, default=SeverityLevel.medium)
    confidence = Column(Float, nullable=False, default=0.0)
    is_active = Column(Boolean, nullable=False, default=True)
    source_document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"))
    extracted_text = Column(Text)
    ai_reasoning = Column(Text)
    metadata_ = Column("metadata", JSONB, default={})
    verified_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    verified_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow)

    # Relationships
    source_document =orm.relationship("Document", back_populates="compatibility_rules")
    violations = orm.relationship("Violation", back_populates="rule")


# ─── Knowledge Nodes ─────────────────────────────────────

class KnowledgeNode(Base):
    __tablename__ = "knowledge_nodes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=_new_uuid)
    neo4j_id = Column(String(255), unique=True)
    node_type = Column(String(100), nullable=False, index=True)
    name = Column(String(512), nullable=False, index=True)
    version = Column(String(100))
    vendor = Column(String(255))
    properties = Column(JSONB, default={})
    embedding_id = Column(String(255))
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow)

    # Relationships
    outgoing_edges = orm.relationship("KnowledgeEdge", back_populates="source_node", foreign_keys="KnowledgeEdge.source_node_id")
    incoming_edges = orm.relationship("KnowledgeEdge", back_populates="target_node", foreign_keys="KnowledgeEdge.target_node_id")


# ─── Knowledge Edges ─────────────────────────────────────

class KnowledgeEdge(Base):
    __tablename__ = "knowledge_edges"

    id = Column(UUID(as_uuid=True), primary_key=True, default=_new_uuid)
    neo4j_id = Column(String(255), unique=True)
    source_node_id = Column(UUID(as_uuid=True), ForeignKey("knowledge_nodes.id", ondelete="CASCADE"), nullable=False)
    target_node_id = Column(UUID(as_uuid=True), ForeignKey("knowledge_nodes.id", ondelete="CASCADE"), nullable=False)
    relationship_type = Column(String(100), nullable=False, index=True)
    properties = Column(JSONB, default={})
    weight = Column(Float, default=1.0)
    source_rule_id = Column(UUID(as_uuid=True), ForeignKey("compatibility_rules.id"))
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    # Relationships
    source_node = orm.relationship("KnowledgeNode", back_populates="outgoing_edges", foreign_keys=[source_node_id])
    target_node = orm.relationship("KnowledgeNode", back_populates="incoming_edges", foreign_keys=[target_node_id])


# ─── Violations ──────────────────────────────────────────

class Violation(Base):
    __tablename__ = "violations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=_new_uuid)
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False)
    rule_id = Column(UUID(as_uuid=True), ForeignKey("compatibility_rules.id"), nullable=False)
    device_state_id = Column(UUID(as_uuid=True), ForeignKey("device_states.id"))
    severity = Column(Enum(SeverityLevel, name="severity_level", create_type=False), nullable=False)
    status = Column(String(50), nullable=False, default="open")
    title = Column(String(512), nullable=False)
    description = Column(Text)
    current_value = Column(String(255))
    expected_value = Column(String(255))
    affected_components = Column(JSONB, default=[])
    root_cause = Column(Text)
    business_impact = Column(Text)
    risk_score = Column(Float, default=0.0)
    remediation_id = Column(UUID(as_uuid=True))
    detected_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    resolved_at = Column(DateTime(timezone=True))
    acknowledged_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow)

    # Relationships
    device = orm.relationship("Device", back_populates="violations")
    rule = orm.relationship("CompatibilityRule", back_populates="violations")
    device_state = orm.relationship("DeviceState", back_populates="violations")


# ─── Remediations ────────────────────────────────────────

class Remediation(Base):
    __tablename__ = "remediations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=_new_uuid)
    violation_id = Column(UUID(as_uuid=True), ForeignKey("violations.id"))
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.id"), nullable=False)
    status = Column(Enum(RemediationStatusEnum, name="remediation_status", create_type=False), nullable=False, default=RemediationStatusEnum.proposed)
    remediation_type = Column(String(100), nullable=False)
    title = Column(String(512), nullable=False)
    description = Column(Text)
    upgrade_path = Column(JSONB, default=[])
    rollback_path = Column(JSONB, default=[])
    deployment_steps = Column(JSONB, default=[])
    estimated_effort = Column(String(100))
    risk_assessment = Column(JSONB, default={})
    ai_confidence = Column(Float, default=0.0)
    ai_reasoning = Column(Text)
    approved_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    approved_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow)

    # Relationships
    device = orm.relationship("Device", back_populates="remediations")


# ─── Simulations ─────────────────────────────────────────

class Simulation(Base):
    __tablename__ = "simulations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=_new_uuid)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    simulation_type = Column(String(100), nullable=False)
    status = Column(Enum(SimulationStatusEnum, name="simulation_status", create_type=False), nullable=False, default=SimulationStatusEnum.draft)
    input_params = Column(JSONB, nullable=False, default={})
    target_changes = Column(JSONB, nullable=False, default={})
    affected_devices = Column(JSONB, default=[])
    predicted_conflicts = Column(JSONB, default=[])
    predicted_failures = Column(JSONB, default=[])
    required_upgrades = Column(JSONB, default=[])
    dependency_analysis = Column(JSONB, default={})
    risk_score = Column(Float, default=0.0)
    risk_summary = Column(Text)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow)


# ─── Audit Logs ──────────────────────────────────────────

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=_new_uuid)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    action = Column(String(255), nullable=False)
    resource_type = Column(String(100), nullable=False)
    resource_id = Column(UUID(as_uuid=True))
    details = Column(JSONB, default={})
    ip_address = Column(INET)
    user_agent = Column(Text)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)


# ─── Agent Runs ──────────────────────────────────────────

class AgentRun(Base):
    __tablename__ = "agent_runs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=_new_uuid)
    agent_name = Column(String(100), nullable=False, index=True)
    agent_type = Column(String(100), nullable=False)
    status = Column(Enum(AgentStatusEnum, name="agent_status", create_type=False), nullable=False, default=AgentStatusEnum.pending)
    input_data = Column(JSONB, default={})
    output_data = Column(JSONB, default={})
    error_message = Column(Text)
    tokens_used = Column(Integer, default=0)
    cost_usd = Column(Float, default=0.0)
    duration_ms = Column(Integer)
    parent_run_id = Column(UUID(as_uuid=True), ForeignKey("agent_runs.id"))
    triggered_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)

    # Relationships
    triggered_by_user =orm.relationship("User", back_populates="agent_runs")
    children = orm.relationship("AgentRun", backref="parent_run", remote_side=[id])


# ─── Embeddings ──────────────────────────────────────────

class Embedding(Base):
    __tablename__ = "embeddings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=_new_uuid)
    source_type = Column(String(100), nullable=False, index=True)
    source_id = Column(UUID(as_uuid=True), nullable=False)
    chunk_index = Column(Integer, nullable=False, default=0)
    content = Column(Text, nullable=False)
    content_hash = Column(String(128), nullable=False)
    qdrant_point_id = Column(String(255))
    model = Column(String(100), nullable=False, default="text-embedding-3-large")
    dimensions = Column(Integer, nullable=False, default=3072)
    metadata_ = Column("metadata", JSONB, default={})
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
