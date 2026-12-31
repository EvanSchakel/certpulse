from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.db import get_db
from app.routers.analytics import router as analytics_router
from app.routers.incidents import router as incidents_router
from app.routers.services import router as services_router

app = FastAPI(title="CertPulse API", version="0.1.0")
app.include_router(services_router)
app.include_router(incidents_router)
app.include_router(analytics_router)


@app.get("/api/v1/health")
async def health(db: AsyncSession = Depends(get_db)) -> dict[str, str]:
    try:
        await db.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(status_code=503, detail="database unavailable") from exc
    return {"status": "ok", "database": "ok"}
