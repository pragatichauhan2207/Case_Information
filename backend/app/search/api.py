"""The search, suggestion and case detail routes."""

import duckdb
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, sessionmaker

from app.db.session import SessionLocal, get_session
from app.loader.details import ensure_case_details
from app.loader.source import connect
from app.search import cache
from app.search.cases import case_view
from app.search.detect import detect
from app.search.names import suggest
from app.search.query import search

router = APIRouter()

_source: duckdb.DuckDBPyConnection | None = None


def get_sessions() -> sessionmaker:
    """The session factory, for code that opens its own sessions."""
    return SessionLocal


def get_source() -> duckdb.DuckDBPyConnection:
    """A connection to the source data. Each request gets its own cursor."""
    global _source
    if _source is None:
        _source = connect()
    return _source.cursor()


@router.get("/search")
def search_cases(
    q: str = Query(min_length=1, max_length=200),
    court: str | None = None,
    year: int | None = Query(default=None, ge=1800, le=2100),
    page: int = Query(default=1, ge=1, le=10_000),
    session: Session = Depends(get_session),
):
    """Find cases by name, case number or CNR."""
    query = detect(q)
    if not query.text:
        raise HTTPException(422, "q is empty")

    key = cache.make_key(query.kind, query.text, court, year, page)
    if (cached := cache.get(key)) is not None:
        return cached
    result = search(session, query, court, year, page)
    cache.put(key, result)
    return result


@router.get("/suggest")
def suggest_names(
    q: str = Query(min_length=3, max_length=100),
    session: Session = Depends(get_session),
):
    """Up to 8 party names for the typed text."""
    return suggest(session, q, limit=8)


@router.get("/cases/{case_id}")
def get_case(
    case_id: int,
    session: Session = Depends(get_session),
    sessions: sessionmaker = Depends(get_sessions),
    source: duckdb.DuckDBPyConnection = Depends(get_source),
):
    """A case with its details. The details are fetched from the source on first open."""
    if case_view(session, case_id) is None:
        raise HTTPException(404, "Unknown case")
    try:
        ensure_case_details(sessions, source, case_id)
    except duckdb.Error as error:
        raise HTTPException(503, "The source is not available") from error
    session.expire_all()  # the details were saved by another session
    return case_view(session, case_id)
