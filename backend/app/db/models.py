from datetime import date

from sqlalchemy import ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Court(Base):
    __tablename__ = "courts"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String, unique=True)
    name: Mapped[str] = mapped_column(String)


class Case(Base):
    """Slim index: one row per case, enough to search and to find the source row."""

    __tablename__ = "cases"
    __table_args__ = (
        UniqueConstraint(
            "court_id",
            "cnr",
            "decision_date",
            "case_number",
            name="uq_cases_court_cnr_decision_date_case_number",
            postgresql_nulls_not_distinct=True,
        ),
        Index("ix_cases_court_id_year", "court_id", "year"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    court_id: Mapped[int] = mapped_column(ForeignKey("courts.id"))
    year: Mapped[int] = mapped_column(Integer)
    bench: Mapped[str | None] = mapped_column(String)
    cnr: Mapped[str | None] = mapped_column(String, index=True)
    case_number: Mapped[str | None] = mapped_column(String)
    title: Mapped[str | None] = mapped_column(Text)
    decision_date: Mapped[date | None]
    disposal_nature: Mapped[str | None] = mapped_column(String)
