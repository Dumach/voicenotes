"""add transcription_filename

Revision ID: b3f2c91d4a78
Revises: 27a5339d35b5
Create Date: 2026-12-17 12:30:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa
import sqlmodel
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b3f2c91d4a78"
down_revision: str | Sequence[str] | None = "27a5339d35b5"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "audio",
        sa.Column(
            "transcription_filename", sqlmodel.sql.sqltypes.AutoString(), nullable=True
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("audio", "transcription_filename")
