from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Incident, IncidentEvent


async def record_probe_outcome(
    db: AsyncSession,
    service_id: int,
    is_healthy: bool,
    reason: str | None = None,
) -> Incident | None:
    open_inc = (
        await db.execute(
            select(Incident).where(Incident.service_id == service_id, Incident.status == "OPEN")
        )
    ).scalar_one_or_none()

    if is_healthy:
        if open_inc is not None:
            open_inc.status = "RESOLVED"
            open_inc.resolved_at = datetime.now(timezone.utc)
            db.add(IncidentEvent(incident_id=open_inc.id, event_type="RESOLVED", details="probe recovered"))
            await db.commit()
        return open_inc

    if open_inc is None:
        inc = Incident(
            service_id=service_id,
            status="OPEN",
            severity="CRITICAL",
            failure_reason=reason or "probe failed",
            consecutive_fails=1,
        )
        db.add(inc)
        try:
            await db.flush()
            db.add(IncidentEvent(incident_id=inc.id, event_type="OPENED", details=inc.failure_reason))
            await db.commit()
            return inc
        except IntegrityError:
            # Concurrent worker already opened an incident for this service
            await db.rollback()
            open_inc = (
                await db.execute(
                    select(Incident).where(Incident.service_id == service_id, Incident.status == "OPEN")
                )
            ).scalar_one()

    open_inc.consecutive_fails += 1
    db.add(IncidentEvent(incident_id=open_inc.id, event_type="FAILURE_REPEAT", details=reason or "repeat failure"))
    await db.commit()
    return open_inc
