# Security Policy

## Reporting a Vulnerability

Please do not report security vulnerabilities through public GitHub issues. Contact the maintainers privately with reproduction steps, affected component, and potential impact.

## Security Architecture Principles

- **Multi-Tenant Isolation**: Every tenant-scoped model carries an `organization_id` foreign key and is filtered via tenant-aware request context and queryset guards.
- **Authentication**: Short-lived JWT access tokens with refresh token rotation and revocation tracking.
- **Authorization**: Explicit role-based access control (RBAC) across Super Admin, Organization Admin, HR Manager, Project Manager, Employee, and Training Coordinator.
- **File Uploads**: Resume and certificate uploads validate file extensions, MIME signatures, and byte-size limits.
- **Auditability**: Authentication events, administrative mutations, permission updates, and allocation approvals are recorded in immutable audit logs.
- **Responsible AI**: AI recommendations support human decision-making and never autonomously execute termination, promotion, or compensation actions.
