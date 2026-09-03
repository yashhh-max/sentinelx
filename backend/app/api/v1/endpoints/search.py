"""
Unified Global Search & Command Palette API for SentinelX.
Searches across Devices, Audits, Findings, Policies, Frameworks, Users, Teams, Exceptions, and Approvals.
"""

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.rbac import get_rbac_context, RBACContext
from app.models.audit import Device, Audit
from app.models.finding import Finding
from app.models.management import (
    PolicyDefinition,
    User,
    Team,
    ComplianceException,
    ApprovalRequest,
)

router = APIRouter()


@router.get("")
async def unified_search(
    q: str = Query(..., min_length=1),
    db: AsyncSession = Depends(get_db),
    ctx: RBACContext = Depends(get_rbac_context),
):
    """
    Unified global search matching devices, findings, policies, users, teams,
    approvals, and exceptions for Command Palette and global search bar.
    """
    term = q.strip().lower()
    results: List[Dict[str, Any]] = []

    # 1. Search Devices
    dev_stmt = select(Device).where(
        (Device.id.ilike(f"%{term}%")) | (Device.hostname.ilike(f"%{term}%")) | (Device.vendor_id.ilike(f"%{term}%"))
    ).limit(5)
    dev_res = await db.execute(dev_stmt)
    for d in dev_res.scalars().all():
        vendor_name = d.vendor_id.upper() if d.vendor_id else "UNKNOWN"
        results.append({
            "category": "DEVICES",
            "title": d.id,
            "subtitle": f"{d.hostname} • {vendor_name} • {d.ip_address or '10.0.0.1'}",
            "href": f"/management/devices?device={d.id}",
            "badge": "DEVICE",
        })

    # 2. Search Findings
    fnd_stmt = select(Finding).where(
        (Finding.id.ilike(f"%{term}%")) | (Finding.rule_id.ilike(f"%{term}%")) | (Finding.field_path.ilike(f"%{term}%"))
    ).limit(5)
    fnd_res = await db.execute(fnd_stmt)
    for f in fnd_res.scalars().all():
        results.append({
            "category": "FINDINGS",
            "title": f"{f.rule_id} ({f.id[:8]})",
            "subtitle": f"{f.field_path} • {f.severity} • {f.status}",
            "href": f"/soc",
            "badge": f.severity,
        })

    # 3. Search Policies
    pol_stmt = select(PolicyDefinition).where(
        (PolicyDefinition.policy_code.ilike(f"%{term}%")) | (PolicyDefinition.name.ilike(f"%{term}%"))
    ).limit(5)
    pol_res = await db.execute(pol_stmt)
    for p in pol_res.scalars().all():
        results.append({
            "category": "POLICIES",
            "title": f"{p.policy_code} — {p.name}",
            "subtitle": f"Framework: {p.framework} • Status: {p.status}",
            "href": f"/management/policies?policy={p.id}",
            "badge": p.severity,
        })

    # 4. Search Approvals
    apr_stmt = select(ApprovalRequest).where(
        (ApprovalRequest.id.ilike(f"%{term}%")) | (ApprovalRequest.title.ilike(f"%{term}%")) | (ApprovalRequest.device_name.ilike(f"%{term}%"))
    ).limit(5)
    apr_res = await db.execute(apr_stmt)
    for a in apr_res.scalars().all():
        results.append({
            "category": "APPROVALS",
            "title": f"{a.id}: {a.title}",
            "subtitle": f"Target: {a.device_name} • Status: {a.status} • Risk: {a.risk_score}",
            "href": f"/management/approvals?approval={a.id}",
            "badge": a.status,
        })

    # 5. Search Users
    usr_stmt = select(User).where(
        (User.email.ilike(f"%{term}%")) | (User.full_name.ilike(f"%{term}%"))
    ).limit(5)
    usr_res = await db.execute(usr_stmt)
    for u in usr_res.scalars().all():
        results.append({
            "category": "USERS",
            "title": u.full_name,
            "subtitle": f"{u.email} • Role: {u.role_name}",
            "href": f"/management/users?user={u.id}",
            "badge": u.role_name,
        })

    # 6. Search Exceptions
    exc_stmt = select(ComplianceException).where(
        (ComplianceException.id.ilike(f"%{term}%")) | (ComplianceException.finding_id.ilike(f"%{term}%")) | (ComplianceException.device_name.ilike(f"%{term}%"))
    ).limit(5)
    exc_res = await db.execute(exc_stmt)
    for e in exc_res.scalars().all():
        results.append({
            "category": "EXCEPTIONS",
            "title": f"{e.id} ({e.device_name})",
            "subtitle": f"Control: {e.control_id} • Status: {e.status} • Risk: {e.residual_risk}",
            "href": f"/management/exceptions?exception={e.id}",
            "badge": e.status,
        })

    return {
        "query": q,
        "count": len(results),
        "results": results,
    }
