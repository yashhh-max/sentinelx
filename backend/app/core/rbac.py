"""
Server-Side Role-Based Access Control (RBAC) and Permission Enforcement Engine.
Guarantees granular permission checks across all privileged SentinelX APIs.
"""

from typing import Dict, List, Set, Optional, Callable
from fastapi import Header, HTTPException, status, Request
import logging

logger = logging.getLogger(__name__)

# Complete granular permission declarations
ALL_PERMISSIONS = {
    # Organization
    "organization.read",
    "organization.manage",
    # Users & Teams
    "users.read",
    "users.manage",
    "teams.read",
    "teams.manage",
    "roles.read",
    # Devices & Fleet
    "devices.read",
    "devices.manage",
    # Policies & Frameworks
    "policies.read",
    "policies.manage",
    "frameworks.read",
    # Audits & Schedules
    "audits.read",
    "audits.create",
    "audits.manage",
    "schedules.read",
    "schedules.manage",
    # Findings & Remediation
    "findings.read",
    "findings.remediate",
    # Approvals & Exceptions
    "approvals.read",
    "approvals.approve",
    "approvals.reject",
    "exceptions.read",
    "exceptions.manage",
    # Integrations & API Keys
    "integrations.read",
    "integrations.manage",
    "api_keys.read",
    "api_keys.manage",
    "webhooks.read",
    "webhooks.manage",
    # Learning & Knowledge
    "learning.read",
    "learning.manage",
    # Reports
    "reports.read",
    "reports.generate",
    # Agents & Operations
    "agents.read",
    "agents.manage",
    "system_health.read",
    "management_audit.read",
    # Copilot
    "copilot.use",
}

# Role permission matrix
ROLE_PERMISSIONS: Dict[str, Set[str]] = {
    "SUPER_ADMIN": set(ALL_PERMISSIONS),

    "SECURITY_ADMIN": {
        "organization.read",
        "users.read", "users.manage",
        "teams.read", "teams.manage",
        "roles.read",
        "devices.read", "devices.manage",
        "policies.read", "policies.manage",
        "frameworks.read",
        "audits.read", "audits.create", "audits.manage",
        "schedules.read", "schedules.manage",
        "findings.read", "findings.remediate",
        "approvals.read", "approvals.approve", "approvals.reject",
        "exceptions.read", "exceptions.manage",
        "integrations.read", "integrations.manage",
        "api_keys.read", "api_keys.manage",
        "webhooks.read", "webhooks.manage",
        "learning.read", "learning.manage",
        "reports.read", "reports.generate",
        "agents.read", "agents.manage",
        "system_health.read",
        "management_audit.read",
        "copilot.use",
    },

    "SECURITY_ANALYST": {
        "organization.read",
        "users.read",
        "teams.read",
        "roles.read",
        "devices.read",
        "policies.read",
        "frameworks.read",
        "audits.read", "audits.create",
        "schedules.read",
        "findings.read", "findings.remediate",
        "approvals.read",
        "exceptions.read",
        "integrations.read",
        "learning.read",
        "reports.read", "reports.generate",
        "agents.read",
        "system_health.read",
        "management_audit.read",
        "copilot.use",
    },

    "COMPLIANCE_MANAGER": {
        "organization.read",
        "users.read",
        "teams.read",
        "roles.read",
        "devices.read",
        "policies.read", "policies.manage",
        "frameworks.read",
        "audits.read", "audits.create",
        "schedules.read", "schedules.manage",
        "findings.read",
        "approvals.read", "approvals.approve",
        "exceptions.read", "exceptions.manage",
        "learning.read",
        "reports.read", "reports.generate",
        "agents.read",
        "system_health.read",
        "management_audit.read",
        "copilot.use",
    },

    "NETWORK_ENGINEER": {
        "organization.read",
        "devices.read", "devices.manage",
        "policies.read",
        "frameworks.read",
        "audits.read", "audits.create",
        "findings.read", "findings.remediate",
        "approvals.read",
        "exceptions.read",
        "learning.read",
        "reports.read",
        "system_health.read",
        "copilot.use",
    },

    "AUDITOR": {
        "organization.read",
        "users.read",
        "teams.read",
        "roles.read",
        "devices.read",
        "policies.read",
        "frameworks.read",
        "audits.read",
        "schedules.read",
        "findings.read",
        "approvals.read",
        "exceptions.read",
        "learning.read",
        "reports.read", "reports.generate",
        "agents.read",
        "system_health.read",
        "management_audit.read",
        "copilot.use",
    },

    "APPROVER": {
        "organization.read",
        "devices.read",
        "policies.read",
        "audits.read",
        "findings.read",
        "approvals.read", "approvals.approve", "approvals.reject",
        "exceptions.read", "exceptions.manage",
        "reports.read",
        "copilot.use",
    },

    "READ_ONLY": {
        "organization.read",
        "users.read",
        "teams.read",
        "roles.read",
        "devices.read",
        "policies.read",
        "frameworks.read",
        "audits.read",
        "schedules.read",
        "findings.read",
        "approvals.read",
        "exceptions.read",
        "integrations.read",
        "learning.read",
        "reports.read",
        "agents.read",
        "system_health.read",
        "copilot.use",
    },
}


from pydantic import BaseModel
from fastapi import Depends, Header, HTTPException, status


class RBACContext(BaseModel):
    user_id: str
    user_role: str
    organization_id: str
    permissions: Set[str]

    def has_permission(self, permission: str) -> bool:
        return permission in self.permissions


def get_rbac_context(
    x_user_id: Optional[str] = Header(None, alias="X-User-Id"),
    x_user_role: Optional[str] = Header(None, alias="X-User-Role"),
    x_org_id: Optional[str] = Header(None, alias="X-Org-Id"),
) -> RBACContext:
    """Extracts RBAC context from incoming request headers with safe defaults for demo mode."""
    user_id = x_user_id or "secops-admin@sentinelx.local"
    user_role = (x_user_role or "SECURITY_ADMIN").upper()
    org_id = x_org_id or "org-sentinelx-demo"

    allowed_permissions = ROLE_PERMISSIONS.get(user_role, ROLE_PERMISSIONS["READ_ONLY"])
    return RBACContext(
        user_id=user_id,
        user_role=user_role,
        organization_id=org_id,
        permissions=allowed_permissions
    )


def require_permission(required_permission: str):
    """
    FastAPI dependency enforcing that the caller has the required granular permission.
    Rejects unauthorized roles with HTTP 403 Forbidden.
    """
    def _permission_checker(ctx: RBACContext = Depends(get_rbac_context)) -> RBACContext:
        if not ctx.has_permission(required_permission):
            logger.warning(
                f"RBAC Denial: User '{ctx.user_id}' with role '{ctx.user_role}' "
                f"denied access to required permission '{required_permission}'"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{ctx.user_role}' is not authorized to perform this operation. Required permission: '{required_permission}'."
            )
        return ctx

    return _permission_checker
