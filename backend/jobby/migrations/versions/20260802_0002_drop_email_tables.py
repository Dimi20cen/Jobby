"""drop gmail email tables

Revision ID: 20260802_0002
Revises: 20260801_0001
Create Date: 2026-08-02 00:00:00.000000
"""

from collections.abc import Sequence

from alembic import op


revision: str = "20260802_0002"
down_revision: str | None = "20260801_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_table("application_email_links")
    op.drop_table("gmail_messages")


def downgrade() -> None:
    raise NotImplementedError("Email functionality was removed; downgrade is not supported.")
