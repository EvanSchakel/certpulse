import asyncio
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from app.db import SessionLocal
from app.models import Service, ServiceDependency

SAMPLE_SERVICES = [
    ("auth-gateway", "https://mock-targets:8443/healthy", "CRITICAL"),
    ("student-portal", "https://mock-targets:8443/healthy", "CRITICAL"),
    ("vdi-broker", "https://mock-targets:8444/expiring", "CRITICAL"),
    ("lms-web", "https://mock-targets:8443/healthy", "HIGH"),
    ("legacy-erp", "https://mock-targets:8445/expired", "HIGH"),
    ("helpdesk-api", "https://mock-targets:8443/healthy", "STANDARD"),
]

SAMPLE_EDGES = [
    ("auth-gateway", "student-portal"),
    ("auth-gateway", "vdi-broker"),
    ("auth-gateway", "lms-web"),
    ("legacy-erp", "student-portal"),
    ("vdi-broker", "helpdesk-api"),
]


async def seed() -> None:
    async with SessionLocal() as db:
        by_name: dict[str, Service] = {}
        for name, url, tier in SAMPLE_SERVICES:
            existing = (await db.execute(select(Service).where(Service.name == name))).scalar_one_or_none()
            if existing is None:
                existing = Service(name=name, url=url, tier=tier)
                db.add(existing)
                await db.flush()
            by_name[name] = existing
        for up, down in SAMPLE_EDGES:
            stmt = (
                pg_insert(ServiceDependency)
                .values(upstream_id=by_name[up].id, downstream_id=by_name[down].id)
                .on_conflict_do_nothing()
            )
            await db.execute(stmt)
        await db.commit()


if __name__ == "__main__":
    asyncio.run(seed())
