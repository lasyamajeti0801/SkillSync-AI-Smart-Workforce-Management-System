# SkillSync AI – Administrator Manual

## Organization & Tenant Governance
- **Multi-Tenant Isolation**: Every tenant entity inherits `TenantScopedModel` and is filtered automatically via `TenantIsolationMiddleware` and `TenantScopedViewSetMixin`.
- **Role-Based Access Control (RBAC)**: Six explicit roles enforced across DRF permission classes (`accounts/permissions.py`) and React `ProtectedRoute`.
- **Policy Documents (`/api/v1/analytics/policies/`)**: Configure `allowed_roles` to control which organization handbooks the AI Assistant can cite for each role.

## Security, Audit & Compliance
- **Rate Limiting**: Configured via `DEFAULT_THROTTLE_CLASSES` (`anon`, `user`, `auth_burst` on login and password-reset endpoints).
- **Audit Logging (`/api/v1/audit/logs/`)**: Tracks login successes, failed authentication attempts, authenticated API mutations, administrative actions, and `401`/`403`/`429` security events.
- **Data Retention**: Configure `data_retention_days` under Organization Settings and execute `POST /api/v1/organizations/retention/apply/` to prune aged logs cleanly.

## Operations & Maintenance
- **Backups & Recovery**: See [BACKUP_RECOVERY.md](BACKUP_RECOVERY.md) for `scripts/backup_db.py` and SHA-256 verified `scripts/restore_db.py`.
- **Production Deployment**: See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md).
