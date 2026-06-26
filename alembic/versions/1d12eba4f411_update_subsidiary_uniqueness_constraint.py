"""update subsidiary uniqueness constraint

Revision ID: 1d12eba4f411
Revises: 3ccd7a2e8925
Create Date: 2026-05-22 11:27:05.000919

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "1d12eba4f411"
down_revision: Union[str, Sequence[str], None] = "3ccd7a2e8925"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.drop_constraint(
        "uq_subsidiary_duplicate",
        "subsidiaries",
        type_="unique",
    )

    op.create_unique_constraint(
        "uq_subsidiary_duplicate",
        "subsidiaries",
        ["name", "address", "email"],
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(
        "uq_subsidiary_duplicate",
        "subsidiaries",
        type_="unique",
    )

    op.create_unique_constraint(
        "uq_subsidiary_duplicate",
        "subsidiaries",
        ["name", "address", "email"],
    )
