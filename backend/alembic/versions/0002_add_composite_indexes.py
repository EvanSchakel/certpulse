"""add composite covering indexes"""
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE INDEX idx_health_checks_service_checked_desc
        ON health_checks (service_id, checked_at DESC)
        INCLUDE (is_healthy, latency_ms, tls_days_left);
        """
    )
    op.execute(
        """
        CREATE INDEX idx_incidents_status_opened
        ON incidents (status, opened_at DESC);
        """
    )


def downgrade() -> None:
    op.drop_index("idx_incidents_status_opened", table_name="incidents")
    op.drop_index("idx_health_checks_service_checked_desc", table_name="health_checks")
