#!/bin/bash
# Initialize multiple PostgreSQL databases
# Used by docker-compose to create both n8n and ads_analytics databases

set -e

function create_db() {
    local database=$1
    echo "Creating database: $database"
    psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" <<-EOSQL
        SELECT 'CREATE DATABASE $database'
        WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '$database')\gexec
EOSQL
}

if [ -n "$POSTGRES_MULTIPLE_DATABASES" ]; then
    for db in $(echo $POSTGRES_MULTIPLE_DATABASES | tr ',' ' '); do
        create_db $db
    done
    echo "Multiple databases created: $POSTGRES_MULTIPLE_DATABASES"
fi
