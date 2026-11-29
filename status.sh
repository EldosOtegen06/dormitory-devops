#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

echo "=== Container status ==="
docker compose ps

echo "=== Application health ==="
curl -fsS http://localhost:5000/health
echo

echo "=== Resource usage ==="
docker compose stats --no-stream

echo "=== Recent logs ==="
docker compose logs --tail=10
