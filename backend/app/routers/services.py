from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.db import get_db
from app.models import Service, ServiceDependency
from app.schemas import DependencyCreate, ServiceCreate, ServiceOut

router = APIRouter(prefix="/api/v1/services", tags=["services"])


@router.post("", response_model=ServiceOut, status_code=status.HTTP_201_CREATED)
async def create_service(payload: ServiceCreate, db: AsyncSession = Depends(get_db)) -> Service:
    svc = Service(
        name=payload.name,
        url=str(payload.url),
        tier=payload.tier,
        check_interval_s=payload.check_interval_s,
    )
    db.add(svc)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(status_code=409, detail="service name already exists") from exc
    await db.refresh(svc)
    return svc


@router.get("", response_model=list[ServiceOut])
async def list_services(db: AsyncSession = Depends(get_db)) -> list[Service]:
    res = await db.execute(select(Service).order_by(Service.id))
    return list(res.scalars().all())


@router.post("/{service_id}/dependencies", status_code=status.HTTP_201_CREATED)
async def add_dependency(
    service_id: int,
    payload: DependencyCreate,
    db: AsyncSession = Depends(get_db),
) -> dict[str, int]:
    if service_id == payload.downstream_id:
        raise HTTPException(status_code=400, detail="service cannot depend on itself")
    edge = ServiceDependency(upstream_id=service_id, downstream_id=payload.downstream_id)
    db.add(edge)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(status_code=400, detail="invalid or duplicate dependency") from exc
    return {"upstream_id": service_id, "downstream_id": payload.downstream_id}
