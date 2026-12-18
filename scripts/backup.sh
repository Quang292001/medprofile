#!/usr/bin/env bash
# Nightly logical backup of Postgres with retention. Run from the project dir (cron/systemd timer).
set -euo pipefail
cd "$(dirname "$0")/.."
BACKUP_DIR="${BACKUP_DIR:-./backups}"
KEEP_DAYS="${KEEP_DAYS:-14}"
mkdir -p "$BACKUP_DIR"
chmod 700 "$BACKUP_DIR"
OUT="$BACKUP_DIR/medprofile-$(date +%Y%m%d-%H%M%S).sql.gz"
docker compose exec -T db pg_dump -U medprofile --no-owner medprofile | gzip > "$OUT.tmp"
gzip -t "$OUT.tmp"                      # refuse to keep a corrupt archive
mv "$OUT.tmp" "$OUT"
find "$BACKUP_DIR" -name 'medprofile-*.sql.gz' -mtime +"$KEEP_DAYS" -delete
echo "backup ok: $OUT ($(du -h "$OUT" | cut -f1))"
