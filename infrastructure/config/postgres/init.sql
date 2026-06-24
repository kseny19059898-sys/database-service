-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Create schemas
CREATE SCHEMA IF NOT EXISTS video_ingestion;
CREATE SCHEMA IF NOT EXISTS machines;
CREATE SCHEMA IF NOT EXISTS search_queries;
CREATE SCHEMA IF NOT EXISTS system;

-- Create application user
CREATE USER db_service_user WITH PASSWORD 'db_service_password';

-- Grant database-level privileges
GRANT ALL PRIVILEGES ON DATABASE youtube_parser TO db_service_user;

-- Grant schema usage and privileges
GRANT USAGE ON SCHEMA video_ingestion TO db_service_user;
GRANT USAGE ON SCHEMA machines TO db_service_user;
GRANT USAGE ON SCHEMA search_queries TO db_service_user;
GRANT USAGE ON SCHEMA system TO db_service_user;

GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA video_ingestion TO db_service_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA machines TO db_service_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA search_queries TO db_service_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA system TO db_service_user;

GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA video_ingestion TO db_service_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA machines TO db_service_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA search_queries TO db_service_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA system TO db_service_user;

-- Set default privileges so future tables/sequences are also accessible
ALTER DEFAULT PRIVILEGES IN SCHEMA video_ingestion GRANT ALL PRIVILEGES ON TABLES TO db_service_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA machines GRANT ALL PRIVILEGES ON TABLES TO db_service_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA search_queries GRANT ALL PRIVILEGES ON TABLES TO db_service_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA system GRANT ALL PRIVILEGES ON TABLES TO db_service_user;

ALTER DEFAULT PRIVILEGES IN SCHEMA video_ingestion GRANT ALL PRIVILEGES ON SEQUENCES TO db_service_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA machines GRANT ALL PRIVILEGES ON SEQUENCES TO db_service_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA search_queries GRANT ALL PRIVILEGES ON SEQUENCES TO db_service_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA system GRANT ALL PRIVILEGES ON SEQUENCES TO db_service_user;
