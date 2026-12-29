"""Party names taken from case titles, and suggestions from them."""

from sqlalchemy import text
from sqlalchemy.orm import Session

# Titles look like "WP(C)/60/2023 of A Vs B". Drop the case number, split on "Vs",
# and write each party once: upper case, single spaces, no edge punctuation.
_BUILD = text(r"""
    INSERT INTO party_names (name, case_count)
    SELECT name, count(*)
    FROM (
        SELECT btrim(upper(regexp_replace(party, '\s+', ' ', 'g')), ' .,;:-') AS name
        FROM cases,
             regexp_split_to_table(
                 regexp_replace(title, '^.{0,40}?/\d+/\d{4}\s+of\s+', '', 'i'),
                 '\s+vs\.?\s+',
                 'i'
             ) AS party
        WHERE title IS NOT NULL
    ) AS parties
    WHERE length(name) >= 3
    GROUP BY name
    ON CONFLICT (name) DO UPDATE SET case_count = excluded.case_count
""")


def build_party_names(session: Session) -> int:
    """Add the names of all loaded cases and refresh their counts. Safe to run again."""
    session.execute(_BUILD)
    return session.execute(text("SELECT count(*) FROM party_names")).scalar_one()


def suggest(session: Session, typed: str, limit: int = 8) -> list[str]:
    """Names that contain the typed text, those that start with it first."""
    wanted = " ".join(typed.upper().split())
    escaped = wanted.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    rows = session.execute(
        text(r"""
            SELECT name FROM party_names
            WHERE name LIKE '%' || :escaped || '%'
            ORDER BY (name LIKE :escaped || '%') DESC, case_count DESC, name
            LIMIT :limit
        """),
        {"escaped": escaped, "limit": limit},
    )
    return [row[0] for row in rows]
