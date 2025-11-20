-- TOR Analysis Dashboard - PostgreSQL Schema
-- Database: tor_analysis

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS timescaledb;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users Table
CREATE TABLE users (
    user_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'analyst',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);

-- TOR Relays Table
CREATE TABLE tor_relays (
    relay_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    fingerprint VARCHAR(40) UNIQUE NOT NULL,
    nickname VARCHAR(50),
    ip_address INET NOT NULL,
    or_port INTEGER,
    dir_port INTEGER,
    relay_type VARCHAR(10) NOT NULL, -- 'guard', 'middle', 'exit'
    country VARCHAR(2),
    bandwidth_kb BIGINT,
    uptime_seconds BIGINT,
    is_active BOOLEAN DEFAULT true,
    first_seen TIMESTAMP,
    last_seen TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_relays_fingerprint ON tor_relays(fingerprint);
CREATE INDEX idx_relays_type ON tor_relays(relay_type);
CREATE INDEX idx_relays_country ON tor_relays(country);
CREATE INDEX idx_relays_ip ON tor_relays(ip_address);

-- Investigation Cases Table
CREATE TABLE cases (
    case_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    case_number VARCHAR(50) UNIQUE NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'open', -- 'open', 'in_progress', 'closed', 'archived'
    priority VARCHAR(10) NOT NULL DEFAULT 'medium', -- 'low', 'medium', 'high', 'critical'
    created_by UUID NOT NULL REFERENCES users(user_id),
    assigned_to UUID REFERENCES users(user_id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    closed_at TIMESTAMP
);

CREATE INDEX idx_cases_status ON cases(status);
CREATE INDEX idx_cases_priority ON cases(priority);
CREATE INDEX idx_cases_created_by ON cases(created_by);

-- Suspect IPs for Cases
CREATE TABLE case_suspect_ips (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    case_id UUID NOT NULL REFERENCES cases(case_id) ON DELETE CASCADE,
    ip_address INET NOT NULL,
    notes TEXT,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_suspect_ips_case ON case_suspect_ips(case_id);
CREATE INDEX idx_suspect_ips_ip ON case_suspect_ips(ip_address);

-- Packet Captures Table
CREATE TABLE packet_captures (
    capture_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    case_id UUID REFERENCES cases(case_id),
    filename VARCHAR(255) NOT NULL,
    file_path TEXT NOT NULL,
    file_size_bytes BIGINT,
    interface VARCHAR(50),
    filter_expression TEXT,
    packet_count INTEGER,
    duration_seconds REAL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending', -- 'pending', 'active', 'completed', 'failed'
    started_by UUID NOT NULL REFERENCES users(user_id),
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

CREATE INDEX idx_captures_case ON packet_captures(case_id);
CREATE INDEX idx_captures_status ON packet_captures(status);

-- Traffic Analysis Results Table
CREATE TABLE analysis_results (
    analysis_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    capture_id UUID NOT NULL REFERENCES packet_captures(capture_id) ON DELETE CASCADE,
    case_id UUID REFERENCES cases(case_id),
    total_packets INTEGER NOT NULL,
    tor_packets INTEGER,
    non_tor_packets INTEGER,
    unique_src_ips INTEGER,
    unique_dst_ips INTEGER,
    ml_model_used VARCHAR(50),
    ml_accuracy REAL,
    analysis_duration_seconds REAL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

CREATE INDEX idx_analysis_capture ON analysis_results(capture_id);
CREATE INDEX idx_analysis_case ON analysis_results(case_id);

-- Correlation Events Table (TimescaleDB hypertable)
CREATE TABLE correlation_events (
    correlation_id UUID DEFAULT uuid_generate_v4(),
    analysis_id UUID NOT NULL REFERENCES analysis_results(analysis_id) ON DELETE CASCADE,
    entry_node_ip INET NOT NULL,
    exit_node_ip INET NOT NULL,
    entry_relay_id UUID REFERENCES tor_relays(relay_id),
    exit_relay_id UUID REFERENCES tor_relays(relay_id),
    confidence_score REAL NOT NULL,
    correlation_coefficient REAL,
    p_value REAL,
    matched_packets INTEGER,
    time_window_ms INTEGER,
    timestamp TIMESTAMP NOT NULL,
    PRIMARY KEY (correlation_id, timestamp)
);

-- Convert to hypertable for time-series data
SELECT create_hypertable('correlation_events', 'timestamp');

CREATE INDEX idx_correlation_analysis ON correlation_events(analysis_id);
CREATE INDEX idx_correlation_confidence ON correlation_events(confidence_score);
CREATE INDEX idx_correlation_entry_ip ON correlation_events(entry_node_ip);
CREATE INDEX idx_correlation_exit_ip ON correlation_events(exit_node_ip);

-- Circuit Paths Table
CREATE TABLE circuit_paths (
    circuit_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    correlation_id UUID NOT NULL,
    guard_node_id UUID REFERENCES tor_relays(relay_id),
    middle_node_id UUID REFERENCES tor_relays(relay_id),
    exit_node_id UUID REFERENCES tor_relays(relay_id),
    confidence_score REAL NOT NULL,
    session_id VARCHAR(100),
    detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_circuits_correlation ON circuit_paths(correlation_id);
CREATE INDEX idx_circuits_guard ON circuit_paths(guard_node_id);
CREATE INDEX idx_circuits_exit ON circuit_paths(exit_node_id);

-- Network Flow Statistics (TimescaleDB hypertable)
CREATE TABLE network_flows (
    flow_id UUID DEFAULT uuid_generate_v4(),
    capture_id UUID NOT NULL REFERENCES packet_captures(capture_id) ON DELETE CASCADE,
    src_ip INET NOT NULL,
    dst_ip INET NOT NULL,
    src_port INTEGER NOT NULL,
    dst_port INTEGER NOT NULL,
    protocol VARCHAR(10) NOT NULL,
    packet_count INTEGER NOT NULL,
    total_bytes BIGINT NOT NULL,
    flow_duration_seconds REAL,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP NOT NULL,
    PRIMARY KEY (flow_id, start_time)
);

SELECT create_hypertable('network_flows', 'start_time');

CREATE INDEX idx_flows_capture ON network_flows(capture_id);
CREATE INDEX idx_flows_src_ip ON network_flows(src_ip);
CREATE INDEX idx_flows_dst_ip ON network_flows(dst_ip);

-- Reports Table
CREATE TABLE reports (
    report_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    case_id UUID NOT NULL REFERENCES cases(case_id) ON DELETE CASCADE,
    report_type VARCHAR(20) NOT NULL, -- 'pdf', 'json', 'csv'
    filename VARCHAR(255) NOT NULL,
    file_path TEXT NOT NULL,
    file_size_bytes BIGINT,
    include_pcaps BOOLEAN DEFAULT false,
    include_ml_predictions BOOLEAN DEFAULT true,
    generated_by UUID NOT NULL REFERENCES users(user_id),
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_reports_case ON reports(case_id);

-- Audit Logs Table
CREATE TABLE audit_logs (
    log_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(user_id),
    action VARCHAR(50) NOT NULL,
    resource_type VARCHAR(50),
    resource_id UUID,
    details JSONB,
    ip_address INET,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_user ON audit_logs(user_id);
CREATE INDEX idx_audit_action ON audit_logs(action);
CREATE INDEX idx_audit_timestamp ON audit_logs(timestamp);

-- Functions and Triggers

-- Update timestamp trigger
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply to tables
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_relays_updated_at BEFORE UPDATE ON tor_relays
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_cases_updated_at BEFORE UPDATE ON cases
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert sample admin user (password: admin - in production, use proper hashing)
INSERT INTO users (username, email, password_hash, role)
VALUES ('admin', 'admin@tor-analysis.local', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYfZvVnDQ4G', 'admin');
