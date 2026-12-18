# Runbook

## First deploy on a fresh Ubuntu/Debian host
1. Install Docker Engine + compose plugin.
2. `sudo scripts/harden-host.sh` (UFW: only 22/80/443; fail2ban). Then disable SSH password login and root login.
3. `cp .env.example .env`, fill secrets (`openssl rand -base64 48` for `JWT_SECRET`), `chmod 600 .env`.
4. `docker compose up -d --build`; check `docker compose ps` (all healthy) and `curl -k https://localhost/health`.
5. Create the first admin: `docker compose exec api python -m app.cli create-user <name> admin`.

## HTTPS
Caddyfile uses `tls internal` (private CA, fine for a LAN). For a public domain set `SITE_ADDRESS=example.com`
and remove `tls internal`: Caddy then obtains and renews a Let's Encrypt certificate automatically.

## Backups
- Cron (as the deploy user): `15 2 * * * cd /opt/medprofile && scripts/backup.sh >> backups/backup.log 2>&1`
- Keeps 14 days (`KEEP_DAYS`), validates the gzip, directory mode 700.
- **Test a restore regularly**: `scripts/restore.sh backups/<file>.sql.gz` on a staging copy.
- Copy backups off the host (encrypted); a backup on the same disk is not a backup.

## Monitoring
- `GET /health`, container `HEALTHCHECK`, `docker compose logs -f api`.
- Review `GET /admin/audit` for repeated `login_failed`.

## Access control
- `viewer`: read only. `clinician`: read/write patients, measurements, reports. `admin`: everything + audit log.
- Rotating `JWT_SECRET` logs everyone out.

## Next steps (known gaps)
Alembic migrations, login rate limiting, refresh tokens, encryption at rest for the volume/backups, Prometheus metrics, CI pipeline.
