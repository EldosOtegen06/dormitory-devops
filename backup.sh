#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
mkdir -p backups

FILE="backups/dormitory_$(date +%Y%m%d_%H%M%S).sql"

docker compose exec -T db sh -c \
'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' > "$FILE"

test -s "$FILE"
chmod 600 "$FILE"

echo "Backup successful!"
ls -lh "$FILE"
