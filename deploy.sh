#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

echo "Deploying Dormitory Management System..."

docker compose up -d --build --wait

echo "Deployment successful!"
docker compose ps
