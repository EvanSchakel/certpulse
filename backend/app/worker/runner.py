import asyncio
from sqlalchemy import select
from app.db import SessionLocal
from app.models import HealthCheck, Service
from app.worker.prober import inspect_tls_endpoint


async def probe_all_once(max_concurrency: int = 10) -> int:
    sem = asyncio.Semaphore(max_concurrency)
    async with SessionLocal() as db:
        services = list((await db.execute(select(Service).where(Service.is_active.is_(True)))).scalars().all())

    async def _run(svc: Service) -> None:
        async with sem:
            res = await inspect_tls_endpoint(svc.url)
            async with SessionLocal() as sdb:
                sdb.add(
                    HealthCheck(
                        service_id=svc.id,
                        status_code=res.status_code,
                        latency_ms=res.latency_ms,
                        tls_expires_at=res.tls_expires_at,
                        tls_days_left=res.tls_days_left,
                        is_healthy=res.is_healthy,
                        error_message=res.error_message,
                    )
                )
                await sdb.commit()

    await asyncio.gather(*(_run(s) for s in services))
    return len(services)
