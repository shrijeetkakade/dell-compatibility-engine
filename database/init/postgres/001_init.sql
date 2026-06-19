-- ═══════════════════════════════════════════════════════════
-- Dell Compatibility Engine — PostgreSQL Initialization
-- ═══════════════════════════════════════════════════════════

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- ─── ENUM Types ──────────────────────────────────────────
CREATE TYPE user_role AS ENUM ('admin', 'engineer', 'analyst', 'viewer');
CREATE TYPE device_status AS ENUM ('active', 'inactive', 'decommissioned', 'maintenance');
CREATE TYPE compliance_status AS ENUM ('compliant', 'non_compliant', 'warning', 'unknown', 'pending');
CREATE TYPE severity_level AS ENUM ('critical', 'high', 'medium', 'low', 'info');
CREATE TYPE document_status AS ENUM ('uploaded', 'parsing', 'parsed', 'extracting', 'extracted', 'failed', 'archived');
CREATE TYPE agent_status AS ENUM ('pending', 'running', 'completed', 'failed', 'cancelled');
CREATE TYPE rule_type AS ENUM ('requires', 'compatible_with', 'conflicts_with', 'depends_on', 'supported_by', 'supersedes');
CREATE TYPE simulation_status AS ENUM ('draft', 'running', 'completed', 'failed');
CREATE TYPE remediation_status AS ENUM ('proposed', 'approved', 'in_progress', 'completed', 'rejected', 'rolled_back');

-- ─── Users ───────────────────────────────────────────────
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role user_role NOT NULL DEFAULT 'viewer',
    avatar_url VARCHAR(512),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    last_login TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);

-- ─── Devices ─────────────────────────────────────────────
CREATE TABLE devices (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_tag VARCHAR(100) UNIQUE,
    hostname VARCHAR(255),
    device_model VARCHAR(255) NOT NULL,
    device_family VARCHAR(255),
    manufacturer VARCHAR(255) DEFAULT 'Dell',
    serial_number VARCHAR(100),
    location VARCHAR(255),
    department VARCHAR(255),
    owner VARCHAR(255),
    status device_status NOT NULL DEFAULT 'active',
    compliance_status compliance_status NOT NULL DEFAULT 'unknown',
    compliance_score FLOAT DEFAULT 0.0,
    last_scanned TIMESTAMPTZ,
    metadata JSONB DEFAULT '{}',
    tags TEXT[] DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_devices_model ON devices(device_model);
CREATE INDEX idx_devices_family ON devices(device_family);
CREATE INDEX idx_devices_status ON devices(status);
CREATE INDEX idx_devices_compliance ON devices(compliance_status);
CREATE INDEX idx_devices_tags ON devices USING gin(tags);
CREATE INDEX idx_devices_metadata ON devices USING gin(metadata);

-- ─── Device States ───────────────────────────────────────
CREATE TABLE device_states (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    device_id UUID NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
    bios_version VARCHAR(100),
    bios_vendor VARCHAR(255),
    firmware_version VARCHAR(100),
    os_name VARCHAR(255),
    os_version VARCHAR(100),
    os_build VARCHAR(100),
    driver_versions JSONB DEFAULT '{}',
    installed_patches JSONB DEFAULT '[]',
    installed_applications JSONB DEFAULT '[]',
    hardware_config JSONB DEFAULT '{}',
    security_config JSONB DEFAULT '{}',
    is_current BOOLEAN NOT NULL DEFAULT TRUE,
    captured_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_device_states_device ON device_states(device_id);
CREATE INDEX idx_device_states_current ON device_states(device_id, is_current) WHERE is_current = TRUE;
CREATE INDEX idx_device_states_bios ON device_states(bios_version);
CREATE INDEX idx_device_states_os ON device_states(os_name, os_version);

-- ─── Documents ───────────────────────────────────────────
CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    filename VARCHAR(512) NOT NULL,
    original_filename VARCHAR(512) NOT NULL,
    file_path VARCHAR(1024) NOT NULL,
    file_size BIGINT NOT NULL,
    mime_type VARCHAR(100),
    checksum VARCHAR(128),
    status document_status NOT NULL DEFAULT 'uploaded',
    page_count INTEGER,
    doc_type VARCHAR(100),
    doc_version VARCHAR(50),
    source_url VARCHAR(1024),
    parsed_content TEXT,
    metadata JSONB DEFAULT '{}',
    extraction_summary JSONB DEFAULT '{}',
    error_message TEXT,
    uploaded_by UUID REFERENCES users(id),
    parsed_at TIMESTAMPTZ,
    extracted_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_documents_status ON documents(status);
CREATE INDEX idx_documents_type ON documents(doc_type);
CREATE INDEX idx_documents_checksum ON documents(checksum);

-- ─── Compatibility Rules ─────────────────────────────────
CREATE TABLE compatibility_rules (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    rule_id VARCHAR(100) UNIQUE NOT NULL,
    source_component VARCHAR(255) NOT NULL,
    source_version VARCHAR(100),
    source_type VARCHAR(100) NOT NULL,
    relationship rule_type NOT NULL,
    target_component VARCHAR(255) NOT NULL,
    target_version VARCHAR(100),
    target_version_min VARCHAR(100),
    target_version_max VARCHAR(100),
    target_type VARCHAR(100) NOT NULL,
    condition_expression TEXT,
    severity severity_level NOT NULL DEFAULT 'medium',
    confidence FLOAT NOT NULL DEFAULT 0.0,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    source_document_id UUID REFERENCES documents(id),
    extracted_text TEXT,
    ai_reasoning TEXT,
    metadata JSONB DEFAULT '{}',
    verified_by UUID REFERENCES users(id),
    verified_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_rules_source ON compatibility_rules(source_component, source_type);
CREATE INDEX idx_rules_target ON compatibility_rules(target_component, target_type);
CREATE INDEX idx_rules_relationship ON compatibility_rules(relationship);
CREATE INDEX idx_rules_severity ON compatibility_rules(severity);
CREATE INDEX idx_rules_active ON compatibility_rules(is_active) WHERE is_active = TRUE;
CREATE INDEX idx_rules_document ON compatibility_rules(source_document_id);

-- ─── Knowledge Nodes ─────────────────────────────────────
CREATE TABLE knowledge_nodes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    neo4j_id VARCHAR(255) UNIQUE,
    node_type VARCHAR(100) NOT NULL,
    name VARCHAR(512) NOT NULL,
    version VARCHAR(100),
    vendor VARCHAR(255),
    properties JSONB DEFAULT '{}',
    embedding_id VARCHAR(255),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_knowledge_nodes_type ON knowledge_nodes(node_type);
CREATE INDEX idx_knowledge_nodes_name ON knowledge_nodes(name);
CREATE INDEX idx_knowledge_nodes_neo4j ON knowledge_nodes(neo4j_id);

-- ─── Knowledge Edges ─────────────────────────────────────
CREATE TABLE knowledge_edges (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    neo4j_id VARCHAR(255) UNIQUE,
    source_node_id UUID NOT NULL REFERENCES knowledge_nodes(id) ON DELETE CASCADE,
    target_node_id UUID NOT NULL REFERENCES knowledge_nodes(id) ON DELETE CASCADE,
    relationship_type VARCHAR(100) NOT NULL,
    properties JSONB DEFAULT '{}',
    weight FLOAT DEFAULT 1.0,
    source_rule_id UUID REFERENCES compatibility_rules(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_knowledge_edges_source ON knowledge_edges(source_node_id);
CREATE INDEX idx_knowledge_edges_target ON knowledge_edges(target_node_id);
CREATE INDEX idx_knowledge_edges_type ON knowledge_edges(relationship_type);

-- ─── Violations ──────────────────────────────────────────
CREATE TABLE violations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    device_id UUID NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
    rule_id UUID NOT NULL REFERENCES compatibility_rules(id),
    device_state_id UUID REFERENCES device_states(id),
    severity severity_level NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'open',
    title VARCHAR(512) NOT NULL,
    description TEXT,
    current_value VARCHAR(255),
    expected_value VARCHAR(255),
    affected_components JSONB DEFAULT '[]',
    root_cause TEXT,
    business_impact TEXT,
    risk_score FLOAT DEFAULT 0.0,
    remediation_id UUID,
    detected_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    resolved_at TIMESTAMPTZ,
    acknowledged_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_violations_device ON violations(device_id);
CREATE INDEX idx_violations_rule ON violations(rule_id);
CREATE INDEX idx_violations_severity ON violations(severity);
CREATE INDEX idx_violations_status ON violations(status);
CREATE INDEX idx_violations_detected ON violations(detected_at);

-- ─── Remediations ────────────────────────────────────────
CREATE TABLE remediations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    violation_id UUID REFERENCES violations(id),
    device_id UUID NOT NULL REFERENCES devices(id),
    status remediation_status NOT NULL DEFAULT 'proposed',
    remediation_type VARCHAR(100) NOT NULL,
    title VARCHAR(512) NOT NULL,
    description TEXT,
    upgrade_path JSONB DEFAULT '[]',
    rollback_path JSONB DEFAULT '[]',
    deployment_steps JSONB DEFAULT '[]',
    estimated_effort VARCHAR(100),
    risk_assessment JSONB DEFAULT '{}',
    ai_confidence FLOAT DEFAULT 0.0,
    ai_reasoning TEXT,
    approved_by UUID REFERENCES users(id),
    approved_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_remediations_violation ON remediations(violation_id);
CREATE INDEX idx_remediations_device ON remediations(device_id);
CREATE INDEX idx_remediations_status ON remediations(status);

-- ─── Simulations ─────────────────────────────────────────
CREATE TABLE simulations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    simulation_type VARCHAR(100) NOT NULL,
    status simulation_status NOT NULL DEFAULT 'draft',
    input_params JSONB NOT NULL DEFAULT '{}',
    target_changes JSONB NOT NULL DEFAULT '{}',
    affected_devices JSONB DEFAULT '[]',
    predicted_conflicts JSONB DEFAULT '[]',
    predicted_failures JSONB DEFAULT '[]',
    required_upgrades JSONB DEFAULT '[]',
    dependency_analysis JSONB DEFAULT '{}',
    risk_score FLOAT DEFAULT 0.0,
    risk_summary TEXT,
    created_by UUID REFERENCES users(id),
    completed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_simulations_status ON simulations(status);
CREATE INDEX idx_simulations_type ON simulations(simulation_type);

-- ─── Audit Logs ──────────────────────────────────────────
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    action VARCHAR(255) NOT NULL,
    resource_type VARCHAR(100) NOT NULL,
    resource_id UUID,
    details JSONB DEFAULT '{}',
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_audit_logs_user ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_action ON audit_logs(action);
CREATE INDEX idx_audit_logs_resource ON audit_logs(resource_type, resource_id);
CREATE INDEX idx_audit_logs_created ON audit_logs(created_at);

-- ─── Agent Runs ──────────────────────────────────────────
CREATE TABLE agent_runs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_name VARCHAR(100) NOT NULL,
    agent_type VARCHAR(100) NOT NULL,
    status agent_status NOT NULL DEFAULT 'pending',
    input_data JSONB DEFAULT '{}',
    output_data JSONB DEFAULT '{}',
    error_message TEXT,
    tokens_used INTEGER DEFAULT 0,
    cost_usd FLOAT DEFAULT 0.0,
    duration_ms INTEGER,
    parent_run_id UUID REFERENCES agent_runs(id),
    triggered_by UUID REFERENCES users(id),
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_agent_runs_name ON agent_runs(agent_name);
CREATE INDEX idx_agent_runs_status ON agent_runs(status);
CREATE INDEX idx_agent_runs_parent ON agent_runs(parent_run_id);

-- ─── Embeddings ──────────────────────────────────────────
CREATE TABLE embeddings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    source_type VARCHAR(100) NOT NULL,
    source_id UUID NOT NULL,
    chunk_index INTEGER NOT NULL DEFAULT 0,
    content TEXT NOT NULL,
    content_hash VARCHAR(128) NOT NULL,
    qdrant_point_id VARCHAR(255),
    model VARCHAR(100) NOT NULL DEFAULT 'text-embedding-3-large',
    dimensions INTEGER NOT NULL DEFAULT 3072,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_embeddings_source ON embeddings(source_type, source_id);
CREATE INDEX idx_embeddings_hash ON embeddings(content_hash);
CREATE UNIQUE INDEX idx_embeddings_unique ON embeddings(source_type, source_id, chunk_index);

-- ─── Updated At Trigger ──────────────────────────────────
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_devices_updated_at BEFORE UPDATE ON devices FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_documents_updated_at BEFORE UPDATE ON documents FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_compatibility_rules_updated_at BEFORE UPDATE ON compatibility_rules FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_knowledge_nodes_updated_at BEFORE UPDATE ON knowledge_nodes FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_violations_updated_at BEFORE UPDATE ON violations FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_remediations_updated_at BEFORE UPDATE ON remediations FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_simulations_updated_at BEFORE UPDATE ON simulations FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ─── Seed Admin User ─────────────────────────────────────
INSERT INTO users (email, hashed_password, full_name, role) VALUES
('admin@dell.com', '$2b$12$LQv3c1yqBo9SkvXS7QTJPOoGt0FYnSGKZPNnqQzH3w6Q8PaZaJxXe', 'System Administrator', 'admin');
