from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db import get_db
from app.models import Incident

router = APIRouter(prefix="/api/v1/incidents", tags=["incidents"])


@router.get("")
async def list_incidents(
    status: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> list[dict]:
    stmt = select(Incident).order_by(Incident.opened_at.desc()).limit(limit).offset(offset)
    if status:
        stmt = stmt.where(Incident.status == status)
    rows = (await db.execute(stmt)).scalars().all()
    return [
        {
            "id": i.id,
            "service_id": i.service_id,
            "status": i.status,
            "severity": i.severity,
            "failure_reason": i.failure_reason,
            "consecutive_fails": i.consecutive_fails,
            "opened_at": i.opened_at,
            "resolved_at": i.resolved_at,
        }
        for i in rows
    ]
