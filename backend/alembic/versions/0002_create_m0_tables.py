"""create M0 tables

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-28
"""

import sqlalchemy as sa

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "courts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(), nullable=False, unique=True),
        sa.Column("name", sa.String(), nullable=False),
    )
    op.create_table(
        "judges",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(), nullable=False, unique=True),
    )
    op.create_table(
        "cases",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("court_id", sa.Integer(), sa.ForeignKey("courts.id"), nullable=False),
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("bench", sa.String()),
        sa.Column("cnr", sa.String()),
        sa.Column("case_number", sa.String()),
        sa.Column("title", sa.Text()),
        sa.Column("decision_date", sa.Date()),
        sa.Column("disposal_nature", sa.String()),
        sa.UniqueConstraint(
            "court_id",
            "cnr",
            "decision_date",
            "case_number",
            name="uq_cases_court_cnr_decision_date_case_number",
            postgresql_nulls_not_distinct=True,
        ),
    )
    op.create_index("ix_cases_cnr", "cases", ["cnr"])
    op.create_index("ix_cases_court_id_year", "cases", ["court_id", "year"])
    op.create_table(
        "case_details",
        sa.Column("case_id", sa.Integer(), sa.ForeignKey("cases.id"), primary_key=True),
        sa.Column("description", sa.Text()),
        sa.Column("pdf_link", sa.Text()),
        sa.Column("pdf_key", sa.Text()),
        sa.Column("fetched_at", sa.DateTime(timezone=True)),
    )
    op.create_table(
        "case_judges",
        sa.Column("case_id", sa.Integer(), sa.ForeignKey("cases.id"), primary_key=True),
        sa.Column("judge_id", sa.Integer(), sa.ForeignKey("judges.id"), primary_key=True),
    )
    op.create_table(
        "fetch_status",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("court_id", sa.Integer(), sa.ForeignKey("courts.id"), nullable=False),
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("source_count", sa.Integer()),
        sa.Column("loaded_count", sa.Integer()),
        sa.Column("loaded_at", sa.DateTime(timezone=True)),
        sa.Column("error", sa.Text()),
        sa.UniqueConstraint("court_id", "year"),
    )


def downgrade() -> None:
    op.drop_table("fetch_status")
    op.drop_table("case_judges")
    op.drop_table("case_details")
    op.drop_index("ix_cases_court_id_year", table_name="cases")
    op.drop_index("ix_cases_cnr", table_name="cases")
    op.drop_table("cases")
    op.drop_table("judges")
    op.drop_table("courts")
