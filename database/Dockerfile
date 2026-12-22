# TaskFlow database image (PostgreSQL with schema initialisation)
FROM postgres:16-alpine

# Runs automatically the first time the data volume is created
COPY init.sql /docker-entrypoint-initdb.d/01-init.sql

EXPOSE 5432
