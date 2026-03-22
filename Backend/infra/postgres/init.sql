-- PostgreSQL initialization script
-- Creates app role and DB if running outside docker-compose

-- Extension for UUID generation
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create app role
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'devmind') THEN
        CREATE ROLE devmind WITH LOGIN PASSWORD 'devmind_secret';
    END IF;
END
$$;

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE devmind_db TO devmind;
GRANT ALL ON SCHEMA public TO devmind;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO devmind;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO devmind;
