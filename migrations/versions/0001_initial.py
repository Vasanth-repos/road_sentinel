"""Create the Phase 3 PostGIS schema."""
from alembic import op
from road_sentinel import db_models  # noqa: F401

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    bind = op.get_bind()
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    db_models.Base.metadata.create_all(bind=bind, checkfirst=True)

def downgrade() -> None:
    for table_name in (
        "regional_advisories", "authority_users", "hazard_lifecycle_history", "static_advisories",
        "road_coverage", "safety_decisions", "hazards", "hazard_observations", "authorized_sources", "road_segments",
    ):
        op.drop_table(table_name)
