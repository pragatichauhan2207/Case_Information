from fastapi import Depends, FastAPI
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Court
from app.db.session import get_session
from app.search.api import router as search_router

app = FastAPI(title="Case Information")
app.include_router(search_router)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/courts")
def list_courts(session: Session = Depends(get_session)):
    """The High Courts, in alphabetical order."""
    courts = session.scalars(select(Court).order_by(Court.name))
    return [{"code": court.code, "name": court.name} for court in courts]
