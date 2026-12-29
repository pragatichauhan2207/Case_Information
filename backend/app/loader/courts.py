"""The 25 High Courts and how to save them.

Codes and names are copied from court-codes.json in the dataset repository:
https://github.com/vanga/indian-high-court-judgments
"""

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.db.models import Court

COURTS = {
    "1~12": "High Court of Jammu and Kashmir",
    "2~5": "High Court of Himachal Pradesh",
    "3~22": "High Court of Punjab and Haryana",
    "5~15": "High Court of Uttarakhand",
    "7~26": "High Court of Delhi",
    "8~9": "High Court of Rajasthan",
    "9~13": "Allahabad High Court",
    "10~8": "Patna High Court",
    "11~24": "High Court of Sikkim",
    "14~25": "High Court of Manipur",
    "16~20": "High Court of Tripura",
    "17~21": "High Court of Meghalaya",
    "18~6": "Gauhati High Court",
    "19~16": "Calcutta High Court",
    "20~7": "High Court of Jharkhand",
    "21~11": "High Court of Orissa",
    "22~18": "High Court of Chhattisgarh",
    "23~23": "High Court of Madhya Pradesh",
    "24~17": "High Court of Gujarat",
    "27~1": "Bombay High Court",
    "28~2": "High Court of Andhra Pradesh",
    "29~3": "High Court of Karnataka",
    "32~4": "High Court of Kerala",
    "33~10": "Madras High Court",
    "36~29": "High Court for State of Telangana",
}


def s3_code(code: str) -> str:
    """Return the court code as S3 folder names write it: 11~24 becomes 11_24."""
    return code.replace("~", "_")


def load_courts(session: Session) -> None:
    """Insert all courts. Running it again updates names and adds no duplicates."""
    rows = [{"code": code, "name": name} for code, name in COURTS.items()]
    statement = insert(Court).values(rows)
    statement = statement.on_conflict_do_update(
        index_elements=[Court.code],
        set_={"name": statement.excluded.name},
    )
    session.execute(statement)
