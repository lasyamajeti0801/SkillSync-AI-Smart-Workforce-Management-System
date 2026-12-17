# Security Architecture & Hardening Controls

## Authentication & Session Security
- **JWT Access & Refresh Rotation**: `djangorestframework-simplejwt` with 30-minute access tokens, 7-day rotating refresh tokens, and token blacklisting (`BLACKLIST_AFTER_ROTATION = True`).
- **Password Security**: Django PBKDF2 hashing + single-use cryptographic `PasswordResetToken` with expiration.
- **Session Revocation**: Active sessions tracked in `UserSession` allowing users/admins to revoke specific JTIs.

## Multi-Tenant Isolation & Authorization
- All operational data models inherit `TenantScopedModel` enforcing foreign keys to `Organization`.
- `TenantIsolationMiddleware` and `TenantScopedViewSetMixin` isolate every query strictly to `request.user.organization`.
- Six RBAC roles (`super_admin`, `org_admin`, `hr_manager`, `project_manager`, `employee`, `training_coordinator`) enforced at API views and React routes.

## Network, Input & Audit Hardening
- **API Rate Limiting**: DRF `AnonRateThrottle`, `UserRateThrottle`, and `ScopedRateThrottle` (`auth_burst`) mitigating brute-force attempts.
- **Security Headers**: `X_FRAME_OPTIONS = "DENY"`, `SECURE_CONTENT_TYPE_NOSNIFF = True`, `SECURE_REFERRER_POLICY = "same-origin"`, `HttpOnly` cookies, and production HSTS/HTTPS cookies when `DJANGO_DEBUG=false`.
- **Upload Safety**: Magic-byte validation on PDF/DOCX resumes and allowlist/size checks on certification files.
- **Audit Logs**: `apps.audit` captures login events, mutations, administrative actions, and `401`/`403`/`429` security denials.
