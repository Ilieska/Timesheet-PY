"""lowercase existing emails

Revision ID: 67ad0635929a
Revises: e2727cf90669
Create Date: 2026-05-21 13:40:27.785289

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "67ad0635929a"
down_revision: Union[str, Sequence[str], None] = "e2727cf90669"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _user_duplicate_key(row: sa.RowMapping) -> tuple:
    return (
        row["normalized_email"],
        row["first_name"],
        row["last_name"],
        row["phone_number"],
        row["role"],
        row["password_hash"],
        row["is_active"],
        row["must_change_password"],
        row["subsidiary_id"],
        row["sector_id"],
    )


def _subsidiary_duplicate_key(row: sa.RowMapping) -> tuple:
    return (
        row["normalized_email"],
        row["name"],
        row["phone_number"],
        row["address"],
        row["parent_id"],
    )


def upgrade() -> None:
    connection = op.get_bind()

    # STEP 1: normalize everything first
    op.add_column(
        "users",
        sa.Column("_normalized_email", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "subsidiaries",
        sa.Column("_normalized_email", sa.String(length=255), nullable=True),
    )

    connection.execute(
        sa.text(
            """
            UPDATE users
            SET _normalized_email = lower(email)
            """
        )
    )

    connection.execute(
        sa.text(
            """
            UPDATE subsidiaries
            SET _normalized_email = lower(email)
            """
        )
    )

    # STEP 2: detect duplicates
    user_rows = (
        connection.execute(
            sa.text(
                """
            SELECT
                id,
                _normalized_email AS normalized_email,
                first_name,
                last_name,
                phone_number,
                role,
                password_hash,
                is_active,
                must_change_password,
                subsidiary_id,
                sector_id
            FROM users
            ORDER BY id
            """
            )
        )
        .mappings()
        .all()
    )

    user_groups: dict[tuple, list[sa.RowMapping]] = {}
    for row in user_rows:
        key = _user_duplicate_key(row)
        user_groups.setdefault(key, []).append(row)

    subsidiary_rows = (
        connection.execute(
            sa.text(
                """
            SELECT
                id,
                _normalized_email AS normalized_email,
                name,
                phone_number,
                address,
                parent_id
            FROM subsidiaries
            ORDER BY id
            """
            )
        )
        .mappings()
        .all()
    )

    subsidiary_groups: dict[tuple, list[sa.RowMapping]] = {}
    for row in subsidiary_rows:
        key = _subsidiary_duplicate_key(row)
        subsidiary_groups.setdefault(key, []).append(row)

    # STEP 3: resolve duplicates (keep 1 record)
    for rows in user_groups.values():
        if len(rows) < 2:
            continue

        keep_id = rows[0]["id"]
        duplicate_ids = [row["id"] for row in rows[1:]]

        for duplicate_id in duplicate_ids:
            connection.execute(
                sa.text(
                    """
                    UPDATE attendance
                    SET user_id = :keep_id
                    WHERE user_id = :duplicate_id
                    """
                ),
                {
                    "keep_id": keep_id,
                    "duplicate_id": duplicate_id,
                },
            )

            connection.execute(
                sa.text(
                    """
                    DELETE FROM users
                    WHERE id = :duplicate_id
                    """
                ),
                {"duplicate_id": duplicate_id},
            )

    for rows in subsidiary_groups.values():
        if len(rows) < 2:
            continue

        keep_id = rows[0]["id"]
        duplicate_ids = [row["id"] for row in rows[1:]]

        for duplicate_id in duplicate_ids:
            connection.execute(
                sa.text(
                    """
                    UPDATE subsidiaries
                    SET parent_id = :keep_id
                    WHERE parent_id = :duplicate_id
                    """
                ),
                {
                    "keep_id": keep_id,
                    "duplicate_id": duplicate_id,
                },
            )

            connection.execute(
                sa.text(
                    """
                    UPDATE users
                    SET subsidiary_id = :keep_id
                    WHERE subsidiary_id = :duplicate_id
                    """
                ),
                {
                    "keep_id": keep_id,
                    "duplicate_id": duplicate_id,
                },
            )

            connection.execute(
                sa.text(
                    """
                    UPDATE sectors
                    SET subsidiary_id = :keep_id
                    WHERE subsidiary_id = :duplicate_id
                    """
                ),
                {
                    "keep_id": keep_id,
                    "duplicate_id": duplicate_id,
                },
            )

            connection.execute(
                sa.text(
                    """
                    DELETE FROM subsidiaries
                    WHERE id = :duplicate_id
                    """
                ),
                {"duplicate_id": duplicate_id},
            )

    # users.email is unique, so after removing exact duplicates,
    # any remaining normalized-email collision means those rows are not safe to merge
    remaining_user_conflicts = connection.execute(
        sa.text(
            """
            SELECT _normalized_email
            FROM users
            GROUP BY _normalized_email
            HAVING count(*) > 1
            """
        )
    ).fetchall()

    if remaining_user_conflicts:
        raise RuntimeError(
            "Cannot finish email normalization for users: some rows still collide after lowercasing but are not true duplicates."
        )

    # STEP 4: DONE
    connection.execute(
        sa.text(
            """
            UPDATE users
            SET email = _normalized_email
            """
        )
    )

    connection.execute(
        sa.text(
            """
            UPDATE subsidiaries
            SET email = _normalized_email
            """
        )
    )

    op.drop_column("users", "_normalized_email")
    op.drop_column("subsidiaries", "_normalized_email")


def downgrade() -> None:
    pass
