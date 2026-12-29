"""no overlapping bookings

Revision ID: 27cf618e245b
Revises: 4f6e43725da0
Create Date: 2026-12-29 13:26:27.574766

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '27cf618e245b'
down_revision: Union[str, Sequence[str], None] = '4f6e43725da0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")
    op.execute(
        """
        ALTER TABLE bookings
        ADD CONSTRAINT no_overlapping_bookings
        EXCLUDE USING gist (
            master_id WITH =,
            tstzrange(starts_at, ends_at) WITH &&
        )
        """
    )


def downgrade() -> None:
    op.execute("ALTER TABLE bookings DROP CONSTRAINT no_overlapping_bookings")