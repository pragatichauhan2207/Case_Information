from datetime import date

import pytest
import redis
from fastapi.testclient import TestClient
from sqlalchemy import select, text

from app.db.models import Case, Court
from app.db.session import get_session
from app.main import app
from app.search import api, cache
from app.search.names import build_party_names
from test_load import sessions, source  # noqa: F401  (shared fixtures)


@pytest.fixture
def client(sessions):  # noqa: F811
    def test_session():
        with sessions() as session:
            yield session

    app.dependency_overrides[get_session] = test_session
    app.dependency_overrides[api.get_sessions] = lambda: sessions
    with sessions.begin() as session:
        session.execute(text("TRUNCATE party_names"))
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture(autouse=True)
def no_redis(monkeypatch):
    """Most tests run without Redis; the cache tests bring their own."""
    monkeypatch.setattr(cache, "get", lambda key: None)
    monkeypatch.setattr(cache, "put", lambda key, value: None)


def add_cases(sessions, rows):  # noqa: F811
    """rows: (court code, year, title, cnr, case number)."""
    with sessions.begin() as session:
        courts = {c.code: c.id for c in session.scalars(select(Court))}
        session.add_all(
            Case(
                court_id=courts[code],
                year=year,
                title=title,
                cnr=cnr,
                case_number=number,
                decision_date=date(year, 1, 5),
            )
            for code, year, title, cnr, number in rows
        )


SAMPLE = [
    ("11~24", 2024, "WP(C)/60/2024 of RAMESH SHARMA Vs STATE OF SIKKIM", "SKHC010000602024", "WP(C)/60/2024"),
    ("11~24", 2023, "WP(C)/61/2023 of SURESH KUMAR Vs STATE OF SIKKIM", "SKHC010000612023", "WP(C)/61/2023"),
    ("9~13", 2024, "WP/60/2024 of RAMESH VERMA Vs UNION OF INDIA", "UPHC010000602024", "WP/60/2024"),
]


def test_exact_cnr_and_case_number(client, sessions):  # noqa: F811
    add_cases(sessions, SAMPLE)

    by_cnr = client.get("/search", params={"q": "skhc010000602024"}).json()
    assert [item["cnr"] for item in by_cnr["items"]] == ["SKHC010000602024"]
    assert by_cnr["items"][0]["court"] == "High Court of Sikkim"
    assert by_cnr["has_more"] is False

    by_number = client.get("/search", params={"q": "wp(c) 61/2023"}).json()
    assert [item["cnr"] for item in by_number["items"]] == ["SKHC010000612023"]


def test_word_search_needs_all_words(client, sessions):  # noqa: F811
    add_cases(sessions, SAMPLE)

    found = client.get("/search", params={"q": "ramesh"}).json()["items"]
    assert {item["cnr"] for item in found} == {"SKHC010000602024", "UPHC010000602024"}

    found = client.get("/search", params={"q": "Ramesh Sharma"}).json()["items"]
    assert [item["cnr"] for item in found] == ["SKHC010000602024"]


def test_misspelled_name_uses_trigram(client, sessions):  # noqa: F811
    add_cases(sessions, SAMPLE)

    found = client.get("/search", params={"q": "Sharmaa"}).json()["items"]
    assert [item["cnr"] for item in found] == ["SKHC010000602024"]
    assert client.get("/search", params={"q": "Zzzzzzz"}).json()["items"] == []


def test_trigram_is_not_used_when_words_match(client, sessions):  # noqa: F811
    add_cases(sessions, SAMPLE)

    found = client.get("/search", params={"q": "sikkim"}).json()["items"]
    assert {item["cnr"] for item in found} == {"SKHC010000602024", "SKHC010000612023"}


def test_filters(client, sessions):  # noqa: F811
    add_cases(sessions, SAMPLE)

    def cnrs(**params):
        items = client.get("/search", params={"q": "ramesh", **params}).json()["items"]
        return {item["cnr"] for item in items}

    assert cnrs(court="9~13") == {"UPHC010000602024"}
    assert cnrs(year=2023) == set()
    assert cnrs(court="11~24", year=2024) == {"SKHC010000602024"}


def test_paging(client, sessions):  # noqa: F811
    add_cases(
        sessions,
        [
            ("11~24", 2024, f"WP/{n}/2024 of PARTY Vs STATE", f"SKHC0100{n:04d}2024", f"WP/{n}/2024")
            for n in range(25)
        ],
    )

    first = client.get("/search", params={"q": "party"}).json()
    second = client.get("/search", params={"q": "party", "page": 2}).json()
    assert (len(first["items"]), first["has_more"], first["page_size"]) == (20, True, 20)
    assert (len(second["items"]), second["has_more"], second["page"]) == (5, False, 2)
    assert not {i["id"] for i in first["items"]} & {i["id"] for i in second["items"]}


def test_trigram_not_used_past_the_last_word_page(client, sessions):  # noqa: F811
    add_cases(sessions, SAMPLE)

    far = client.get("/search", params={"q": "ramesh", "page": 5}).json()
    assert far["items"] == []


def test_invalid_input(client):
    assert client.get("/search").status_code == 422
    assert client.get("/search", params={"q": "x", "page": 0}).status_code == 422
    assert client.get("/search", params={"q": "x", "year": "abc"}).status_code == 422
    assert client.get("/suggest", params={"q": "ab"}).status_code == 422


def test_suggest(client, sessions):  # noqa: F811
    add_cases(sessions, SAMPLE)
    with sessions.begin() as session:
        build_party_names(session)
        # Running it again changes nothing.
        assert build_party_names(session) == 5

    names = client.get("/suggest", params={"q": "sik"}).json()
    assert names == ["STATE OF SIKKIM"]
    assert client.get("/suggest", params={"q": "ramesh"}).json() == [
        "RAMESH SHARMA",
        "RAMESH VERMA",
    ]
    assert client.get("/suggest", params={"q": "of s"}).json() == ["STATE OF SIKKIM"]
    assert client.get("/suggest", params={"q": "100%"}).json() == []

    with sessions() as session:
        count = session.execute(
            text("SELECT case_count FROM party_names WHERE name = 'STATE OF SIKKIM'")
        ).scalar_one()
    assert count == 2


def test_suggest_limit(client, sessions):  # noqa: F811
    add_cases(
        sessions,
        [("11~24", 2024, f"A/{n}/2024 of KUMAR {n} Vs B", f"C{n}", f"A/{n}/2024") for n in range(12)],
    )
    with sessions.begin() as session:
        build_party_names(session)
    assert len(client.get("/suggest", params={"q": "kumar"}).json()) == 8


class FakeRedis:
    def __init__(self):
        self.data = {}

    def get(self, key):
        return self.data.get(key)

    def set(self, key, value, ex=None):
        self.data[key] = value


@pytest.fixture
def fake_redis(monkeypatch):
    fake = FakeRedis()
    monkeypatch.undo()  # bring back the real cache functions
    monkeypatch.setattr(cache, "_redis", lambda: fake)
    return fake


def test_cache_is_keyed_by_normalised_query(client, sessions, fake_redis):  # noqa: F811
    add_cases(sessions, SAMPLE)

    first = client.get("/search", params={"q": "Ramesh  Sharma"}).json()
    assert len(fake_redis.data) == 1

    with sessions.begin() as session:
        session.execute(text("DELETE FROM cases"))
    again = client.get("/search", params={"q": " ramesh sharma"}).json()
    assert again == first  # answered from the cache

    client.get("/search", params={"q": "ramesh sharma", "year": 2024})
    assert len(fake_redis.data) == 2


def test_search_works_when_redis_is_down(client, sessions, monkeypatch):  # noqa: F811
    monkeypatch.undo()
    monkeypatch.setattr(
        cache, "_client", redis.Redis(port=1, socket_connect_timeout=0.2)
    )
    monkeypatch.setattr(cache, "_paused_until", 0.0)
    add_cases(sessions, SAMPLE)

    response = client.get("/search", params={"q": "ramesh"})
    assert response.status_code == 200
    assert len(response.json()["items"]) == 2
    assert cache._paused_until > 0  # it will not try Redis again for a while


def test_case_details_are_fetched_once(client, sessions, source, monkeypatch):  # noqa: F811
    from functools import partial

    from app.loader import details, load

    connection, root = source
    load.load_court_year(sessions, connection, "11~24", 2024, root=root)
    with sessions() as session:
        case_id = session.scalars(select(Case.id).where(Case.cnr == "C1")).one()

    reads = []
    real = details.read_case_rows
    monkeypatch.setattr(
        details, "read_case_rows", lambda *a, **k: reads.append(a) or real(*a, **k)
    )
    monkeypatch.setattr(
        api, "ensure_case_details", partial(details.ensure_case_details, root=root)
    )
    app.dependency_overrides[api.get_source] = lambda: connection

    first = client.get(f"/cases/{case_id}")
    second = client.get(f"/cases/{case_id}")

    assert first.status_code == second.status_code == 200
    assert first.json()["cnr"] == "C1"
    assert first.json()["court"] == "High Court of Sikkim"
    assert len(reads) == 1  # the second open did not read the source


def test_unknown_case_is_404(client):
    assert client.get("/cases/999999").status_code == 404


def test_source_down_is_503(client, sessions, source, monkeypatch):  # noqa: F811
    import duckdb

    from app.loader import load

    connection, root = source
    load.load_court_year(sessions, connection, "11~24", 2024, root=root)
    with sessions() as session:
        case_id = session.scalars(select(Case.id).where(Case.cnr == "C1")).one()

    def broken(*args, **kwargs):
        raise duckdb.IOException("S3 is down")

    monkeypatch.setattr(api, "ensure_case_details", broken)
    app.dependency_overrides[api.get_source] = lambda: connection
    assert client.get(f"/cases/{case_id}").status_code == 503
