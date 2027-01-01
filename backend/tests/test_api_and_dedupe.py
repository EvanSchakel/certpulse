import pytest
from httpx import ASGITransport, AsyncClient
from app.db import SessionLocal
from app.main import app
from app.models import Service
from app.services.incident_engine import record_probe_outcome


@pytest.mark.asyncio
async def test_health_endpoint() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res = await client.get("/api/v1/health")
        assert res.status_code == 200
        assert res.json()["database"] == "ok"


@pytest.mark.asyncio
async def test_incident_deduplication() -> None:
    async with SessionLocal() as db:
        svc = Service(name="dedupe-test-svc", url="https://example.com", tier="HIGH")
        db.add(svc)
        await db.commit()
        await db.refresh(svc)

        inc1 = await record_probe_outcome(db, svc.id, False, "timeout")
        inc2 = await record_probe_outcome(db, svc.id, False, "timeout")
        assert inc1 is not None and inc2 is not None
        assert inc1.id == inc2.id
        assert inc2.consecutive_fails == 2

        resolved = await record_probe_outcome(db, svc.id, True)
        assert resolved is not None and resolved.status == "RESOLVED"
