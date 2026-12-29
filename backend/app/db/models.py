from datetime import date, datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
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


class CaseDetail(Base):
    """Full details, fetched from S3 the first time a case is opened."""

    __tablename__ = "case_details"

    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"), primary_key=True)
    description: Mapped[str | None] = mapped_column(Text)
    pdf_link: Mapped[str | None] = mapped_column(Text)
    pdf_key: Mapped[str | None] = mapped_column(Text)
    fetched_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Judge(Base):
    __tablename__ = "judges"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)


class CaseJudge(Base):
    __tablename__ = "case_judges"

    case_id: Mapped[int] = mapped_column(ForeignKey("cases.id"), primary_key=True)
    judge_id: Mapped[int] = mapped_column(ForeignKey("judges.id"), primary_key=True)


class FetchStatus(Base):
    """Load progress per court and year. status: loading, ready or failed."""

    __tablename__ = "fetch_status"
    __table_args__ = (UniqueConstraint("court_id", "year"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    court_id: Mapped[int] = mapped_column(ForeignKey("courts.id"))
    year: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String)
    source_count: Mapped[int | None] = mapped_column(Integer)
    loaded_count: Mapped[int | None] = mapped_column(Integer)
    loaded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error: Mapped[str | None] = mapped_column(Text)


class PartyName(Base):
    """A party name taken from case titles, for suggestions."""

    __tablename__ = "party_names"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)
    case_count: Mapped[int] = mapped_column(Integer, default=0)
