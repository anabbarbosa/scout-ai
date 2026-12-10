"""retail regions

Sephora's regions replace the original sales regions (north_america, brazil, latam, emea,
apac, other). The internal-data tables hold only the demo dataset, which `scout load`
replaces anyway, so their rows are cleared instead of mapped.

Revision ID: 0006
Revises: 0005
Create Date: 2026-12-02 10:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0006"
down_revision: str | Sequence[str] | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

OLD = ("north_america", "brazil", "latam", "emea", "apac", "other")
NEW = ("north_america", "europe", "middle_east", "asia_pacific", "latin_america", "other")
TABLES = ("funnel_metrics", "marketing_spend")


def _check(values: Sequence[str]) -> str:
    return "region IN (" + ", ".join(f"'{value}'" for value in values) + ")"


def _switch(values: Sequence[str]) -> None:
    for table in TABLES:
        op.execute(sa.text(f"DELETE FROM {table}"))
        with op.batch_alter_table(table, schema=None) as batch_op:
            batch_op.drop_constraint(batch_op.f(f"ck_{table}_region"), type_="check")
            batch_op.create_check_constraint(batch_op.f(f"ck_{table}_region"), _check(values))


def upgrade() -> None:
    _switch(NEW)
    # Recommendations become tasks on any task board, not a named tool.
    with op.batch_alter_table("recommendations", schema=None) as batch_op:
        batch_op.alter_column("clickup_task_id", new_column_name="task_id")


def downgrade() -> None:
    with op.batch_alter_table("recommendations", schema=None) as batch_op:
        batch_op.alter_column("task_id", new_column_name="clickup_task_id")
    _switch(OLD)
