#!/usr/bin/env bash
# Create additional PostgreSQL databases needed by n8n and Metabase
# Runs automatically on first docker-compose up via docker-entrypoint-initdb.d
set -e

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" <<-EOSQL
    SELECT 'CREATE DATABASE n8n_freelance' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'n8n_freelance')\gexec
    SELECT 'CREATE DATABASE metabase_freelance' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'metabase_freelance')\gexec
EOSQL

echo "[create-multiple-dbs] n8n_freelance and metabase_freelance databases ready"
