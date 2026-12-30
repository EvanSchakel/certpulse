from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

SUMMARY_SQL = text("""
WITH recent AS (
    SELECT
        service_id,
        is_healthy,
        latency_ms,
        tls_days_left,
        ROW_NUMBER() OVER (PARTITION BY service_id ORDER BY checked_at DESC) AS rn
    FROM health_checks
    WHERE checked_at >= NOW() - INTERVAL '24 hours'
)
SELECT
    s.id AS service_id,
    s.name,
    s.tier,
    ROUND(100.0 * COUNT(*) FILTER (WHERE r.is_healthy) / NULLIF(COUNT(r.service_id), 0), 2) AS uptime_24h_pct,
    PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY r.latency_ms) AS p95_latency_ms,
    MAX(CASE WHEN r.rn = 1 THEN r.tls_days_left END) AS latest_tls_days_left
FROM services s
LEFT JOIN recent r ON r.service_id = s.id
GROUP BY s.id, s.name, s.tier
ORDER BY s.id;
""")


async def fetch_analytics_summary(db: AsyncSession) -> list[dict]:
    rows = (await db.execute(SUMMARY_SQL)).mappings().all()
    return [dict(r) for r in rows]
