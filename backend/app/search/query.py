"""Find cases: exact for CNR and case number, words for names, trigram as the last try."""

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.db.models import Case, Court
from app.search.detect import Query

PAGE_SIZE = 20
TITLE_WORDS = func.to_tsvector("simple", func.coalesce(Case.title, ""))


def search(
    session: Session, query: Query, court: str | None, year: int | None, page: int
) -> dict:
    """Return one page of results. One extra row is read to tell if there are more."""
    offset = (page - 1) * PAGE_SIZE
    rows = _run(session, query, court, year, offset)
    if not rows and query.kind == "name":
        # Trigram only when the word search finds nothing at all, not on a later page.
        if page == 1 or not _has_word_match(session, query, court, year):
            rows = _run_trigram(session, query, court, year, offset)

    return {
        "items": [_item(*row) for row in rows[:PAGE_SIZE]],
        "page": page,
        "page_size": PAGE_SIZE,
        "has_more": len(rows) > PAGE_SIZE,
    }


def _base(court: str | None, year: int | None):
    statement = select(
        Case.id, Case.title, Case.case_number, Case.cnr, Court.name, Case.year
    ).join(Court, Court.id == Case.court_id)
    if court is not None:
        statement = statement.where(Court.code == court)
    if year is not None:
        statement = statement.where(Case.year == year)
    return statement


def _words(query: Query):
    return TITLE_WORDS.op("@@")(func.plainto_tsquery("simple", query.text))


def _run(session: Session, query: Query, court, year, offset: int) -> list:
    statement = _base(court, year)
    if query.kind == "cnr":
        statement = statement.where(Case.cnr == query.text)
    elif query.kind == "case_number":
        statement = statement.where(Case.case_number == query.text)
    else:
        statement = statement.where(_words(query))
    statement = statement.order_by(
        Case.year.desc(), Case.decision_date.desc().nulls_last(), Case.id
    )
    return session.execute(statement.offset(offset).limit(PAGE_SIZE + 1)).all()


def _has_word_match(session: Session, query: Query, court, year) -> bool:
    statement = _base(court, year).where(_words(query)).limit(1)
    return session.execute(statement).first() is not None


def _run_trigram(session: Session, query: Query, court, year, offset: int) -> list:
    """Titles with a word close to the typed text, such as a misspelt name."""
    # `%>` uses the trigram index; the threshold says how close a word has to be.
    session.execute(text("SET LOCAL pg_trgm.word_similarity_threshold = 0.5"))
    statement = (
        _base(court, year)
        .where(Case.title.op("%>")(query.text))
        .order_by(
            func.word_similarity(query.text, Case.title).desc(), Case.year.desc(), Case.id
        )
        .offset(offset)
        .limit(PAGE_SIZE + 1)
    )
    return session.execute(statement).all()


def _item(id, title, case_number, cnr, court, year) -> dict:
    return {
        "id": id,
        "title": title,
        "case_number": case_number,
        "cnr": cnr,
        "court": court,
        "year": year,
    }
