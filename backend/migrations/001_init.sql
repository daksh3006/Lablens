-- Lablens PostgreSQL / Supabase Migration (001_init.sql)
-- Run this in Supabase SQL Editor or via psql when provisioning PostgreSQL.

CREATE TABLE IF NOT EXISTS curated_tests (
    test_id VARCHAR(80) PRIMARY KEY,
    display_name VARCHAR(160) NOT NULL,
    aliases JSONB NOT NULL DEFAULT '[]'::jsonb,
    panel VARCHAR(120) NOT NULL,
    what_it_measures TEXT NOT NULL,
    why_ordered TEXT NOT NULL,
    review_status VARCHAR(40) NOT NULL DEFAULT 'pending_clinician_review',
    reviewed_by VARCHAR(120),
    reviewed_at VARCHAR(40)
);

CREATE TABLE IF NOT EXISTS ephemeral_reports (
    report_id VARCHAR(64) PRIMARY KEY,
    session_token_hash VARCHAR(128) NOT NULL,
    storage_key VARCHAR(256),
    ocr_engine_used VARCHAR(64) NOT NULL,
    is_demo BOOLEAN NOT NULL DEFAULT FALSE,
    biomarkers_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    explanation_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ephemeral_reports_session_hash
    ON ephemeral_reports (session_token_hash);

CREATE INDEX IF NOT EXISTS idx_ephemeral_reports_expires_at
    ON ephemeral_reports (expires_at);
