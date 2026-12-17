# Backup & Disaster Recovery Runbook

## Recovery Objectives
- **RPO (Recovery Point Objective):** <= 24 hours (daily automated snapshots; <= 1 hour recommended with WAL archiving in production PostgreSQL).
- **RTO (Recovery Time Objective):** <= 2 hours for full application database restoration.

## Creating Verified Backups

```bash
python scripts/backup_db.py --output-dir ./backups
```

- When `DATABASE_URL` points to PostgreSQL and `pg_dump` is installed, `backup_db.py` creates a gzip-compressed SQL dump alongside a `.manifest.json` SHA-256 digest.
- In local or portable environments, it writes a compressed Django `dumpdata` JSON archive (`--natural-foreign --natural-primary`) plus `.manifest.json`.

## Integrity Verification & Dry-Run Restore

```bash
python scripts/restore_db.py --manifest ./backups/<artifact>.manifest.json --dry-run
```

Restores always verify SHA-256 digests before touching the database and fail loudly on corruption or missing artifacts.

## Executing a Restore

1. Enable maintenance mode (`docker compose stop backend celery`).
2. Verify checksum via `--dry-run`.
3. For JSON snapshots: `python scripts/restore_db.py --manifest ./backups/<artifact>.manifest.json`.
4. For `pg_dump` archives: `gunzip -c <artifact>.sql.gz | psql "$DATABASE_URL"`.
5. Run `python backend/manage.py migrate --check` and restart services.
