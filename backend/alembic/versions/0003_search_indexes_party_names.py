"""party_names table and the search indexes

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-29
"""

import sqlalchemy as sa

from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "party_names",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(), nullable=False, unique=True),
        sa.Column("case_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.create_index("ix_cases_case_number", "cases", ["case_number"])
    op.execute(
        "CREATE INDEX ix_cases_title_fts ON cases "
        "USING gin (to_tsvector('simple', coalesce(title, '')))"
    )
    # Results are newest first. For a word in most titles ("state"), walking this
    # index and stopping after one page beats sorting millions of matches.
    op.execute(
        "CREATE INDEX ix_cases_recent ON cases "
        "(year DESC, decision_date DESC NULLS LAST, id)"
    )
    op.execute(
        "CREATE INDEX ix_cases_title_trgm ON cases USING gin (title gin_trgm_ops)"
    )
    op.execute(
        "CREATE INDEX ix_party_names_name_trgm ON party_names "
        "USING gin (name gin_trgm_ops)"
    )


def downgrade() -> None:
    op.drop_index("ix_party_names_name_trgm", table_name="party_names")
    op.drop_index("ix_cases_title_trgm", table_name="cases")
    op.drop_index("ix_cases_recent", table_name="cases")
    op.drop_index("ix_cases_title_fts", table_name="cases")
    op.drop_index("ix_cases_case_number", table_name="cases")
    op.drop_table("party_names")
