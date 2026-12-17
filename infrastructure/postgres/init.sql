-- PostgreSQL initialization script for SkillSync AI
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

ALTER DATABASE skillsync_db SET timezone TO 'UTC';
ALTER DATABASE skillsync_db SET statement_timeout TO '30s';
