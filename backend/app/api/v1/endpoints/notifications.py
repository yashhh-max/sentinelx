"""
Notifications API endpoint for SentinelX.
Provides notification listing, unread counts, and status updates.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, update, desc, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.rbac import get_rbac_context, RBACContext
from app.models.management import SystemNotification

router = APIRouter()


@router.get("")
async def list_notifications(
    db: AsyncSession = Depends(get_db),
    ctx: RBACContext = Depends(get_rbac_context),
    unread_only: bool = False,
):
    stmt = select(SystemNotification).order_by(desc(SystemNotification.created_at)).limit(30)
    if unread_only:
        stmt = stmt.where(SystemNotification.is_read == False)

    res = await db.execute(stmt)
    notifs = res.scalars().all()

    unread_count_res = await db.execute(
        select(func.count(SystemNotification.id)).where(SystemNotification.is_read == False)
    )
    unread_count = unread_count_res.scalar() or 0

    return {
        "unread_count": unread_count,
        "notifications": [
            {
                "id": n.id,
                "event_type": n.event_type,
                "title": n.title,
                "message": n.message,
                "severity": n.severity,
                "link": n.link,
                "is_read": n.is_read,
                "created_at": n.created_at.isoformat() if n.created_at else None,
            }
            for n in notifs
        ],
    }


@router.post("/{notification_id}/read")
async def mark_notification_read(
    notification_id: str,
    db: AsyncSession = Depends(get_db),
    ctx: RBACContext = Depends(get_rbac_context),
):
    stmt = select(SystemNotification).where(SystemNotification.id == notification_id)
    res = await db.execute(stmt)
    notif = res.scalars().first()
    if not notif:
        raise HTTPException(status_code=404, detail="Notification not found.")

    notif.is_read = True
    await db.commit()
    return {"id": notif.id, "is_read": True}


@router.post("/read-all")
async def mark_all_notifications_read(
    db: AsyncSession = Depends(get_db),
    ctx: RBACContext = Depends(get_rbac_context),
):
    await db.execute(
        update(SystemNotification).where(SystemNotification.is_read == False).values(is_read=True)
    )
    await db.commit()
    return {"message": "All notifications marked as read."}
