#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

FILE="${1:?Specify backup file}"
test -s "$FILE"

docker compose exec -T db sh -c \
'dropdb --if-exists -U "$POSTGRES_USER" dormitory_restore'

docker compose exec -T db sh -c \
'createdb -U "$POSTGRES_USER" dormitory_restore'

docker compose exec -T db sh -c \
'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d dormitory_restore' < "$FILE"

echo "Restore successful!"

docker compose exec -T db sh -c \
'psql -U "$POSTGRES_USER" -d dormitory_restore -c "SELECT * FROM rooms;"'

docker compose exec -T db sh -c \
'psql -U "$POSTGRES_USER" -d dormitory_restore -c "SELECT * FROM students;"'
