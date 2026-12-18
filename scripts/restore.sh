#!/usr/bin/env bash
# Restore a backup into the running db container: scripts/restore.sh backups/medprofile-XXXX.sql.gz
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -eq 1 ] && [ -f "$1" ] || { echo "usage: $0 <backup.sql.gz>"; exit 2; }
read -r -p "This DROPS and recreates schema 'public'. Type YES to continue: " ok
[ "$ok" = "YES" ] || exit 1
docker compose exec -T db psql -U medprofile -d medprofile -v ON_ERROR_STOP=1 \
  -c 'DROP SCHEMA public CASCADE; CREATE SCHEMA public;'
gunzip -c "$1" | docker compose exec -T db psql -U medprofile -d medprofile -v ON_ERROR_STOP=1 -q
echo "restore ok"
