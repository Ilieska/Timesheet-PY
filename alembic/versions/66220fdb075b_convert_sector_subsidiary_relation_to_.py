"""convert sector subsidiary relation to many to many

Revision ID: 66220fdb075b
Revises: 67ad0635929a
Create Date: 2026-05-21 17:04:22.584227

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "66220fdb075b"
down_revision: Union[str, Sequence[str], None] = "67ad0635929a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    connection = op.get_bind()

    op.create_table(
        "sector_subsidiaries",
        sa.Column("sector_id", sa.Integer(), nullable=False),
        sa.Column("subsidiary_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["sector_id"],
            ["sectors.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["subsidiary_id"],
            ["subsidiaries.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("sector_id", "subsidiary_id"),
    )

    op.create_index(
        "ix_sector_subsidiaries_subsidiary_id",
        "sector_subsidiaries",
        ["subsidiary_id"],
    )

    connection.execute(
        sa.text(
            """
            INSERT INTO sector_subsidiaries (sector_id, subsidiary_id)
            SELECT id, subsidiary_id
            FROM sectors
            WHERE subsidiary_id IS NOT NULL
            """
        )
    )

    op.drop_constraint(
        op.f("sectors_subsidiary_id_fkey"),
        "sectors",
        type_="foreignkey",
    )
    op.drop_column("sectors", "subsidiary_id")

    op.create_unique_constraint(
        "uq_subsidiary_duplicate",
        "subsidiaries",
        ["name", "address", "parent_id"],
    )

    null_user_links = connection.execute(
        sa.text(
            """
            SELECT COUNT(*)
            FROM users
            WHERE subsidiary_id IS NULL OR sector_id IS NULL
            """
        )
    ).scalar_one()

    if null_user_links:
        raise RuntimeError(
            "Cannot apply migration: users.subsidiary_id or users.sector_id contains NULL values."
        )

    op.drop_constraint(op.f("users_sector_id_fkey"), "users", type_="foreignkey")
    op.drop_constraint(op.f("users_subsidiary_id_fkey"), "users", type_="foreignkey")

    op.alter_column(
        "users",
        "subsidiary_id",
        existing_type=sa.INTEGER(),
        nullable=False,
    )
    op.alter_column(
        "users",
        "sector_id",
        existing_type=sa.INTEGER(),
        nullable=False,
    )

    op.create_foreign_key(
        "users_sector_id_fkey",
        "users",
        "sectors",
        ["sector_id"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_foreign_key(
        "users_subsidiary_id_fkey",
        "users",
        "subsidiaries",
        ["subsidiary_id"],
        ["id"],
        ondelete="RESTRICT",
    )


def downgrade() -> None:
    connection = op.get_bind()

    op.drop_constraint("users_subsidiary_id_fkey", "users", type_="foreignkey")
    op.drop_constraint("users_sector_id_fkey", "users", type_="foreignkey")

    op.create_foreign_key(
        op.f("users_subsidiary_id_fkey"),
        "users",
        "subsidiaries",
        ["subsidiary_id"],
        ["id"],
    )
    op.create_foreign_key(
        op.f("users_sector_id_fkey"),
        "users",
        "sectors",
        ["sector_id"],
        ["id"],
    )

    op.alter_column(
        "users",
        "sector_id",
        existing_type=sa.INTEGER(),
        nullable=True,
    )
    op.alter_column(
        "users",
        "subsidiary_id",
        existing_type=sa.INTEGER(),
        nullable=True,
    )

    op.add_column(
        "sectors",
        sa.Column("subsidiary_id", sa.INTEGER(), nullable=True),
    )
    op.create_foreign_key(
        op.f("sectors_subsidiary_id_fkey"),
        "sectors",
        "subsidiaries",
        ["subsidiary_id"],
        ["id"],
    )

    connection.execute(
        sa.text(
            """
            UPDATE sectors s
            SET subsidiary_id = ss.subsidiary_id
            FROM (
                SELECT sector_id, MIN(subsidiary_id) AS subsidiary_id
                FROM sector_subsidiaries
                GROUP BY sector_id
            ) ss
            WHERE s.id = ss.sector_id
            """
        )
    )

    op.drop_constraint("uq_subsidiary_duplicate", "subsidiaries", type_="unique")
    op.drop_index(
        "ix_sector_subsidiaries_subsidiary_id", table_name="sector_subsidiaries"
    )
    op.drop_table("sector_subsidiaries")
