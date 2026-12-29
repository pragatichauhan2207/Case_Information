from fastapi.testclient import TestClient

from app.db.session import get_session
from app.main import app
from test_load import sessions  # noqa: F401  (shared fixture)


def test_courts_api(sessions):  # noqa: F811
    def test_session():
        with sessions() as session:
            yield session

    app.dependency_overrides[get_session] = test_session
    try:
        response = TestClient(app).get("/courts")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    courts = response.json()
    assert len(courts) == 25
    assert courts[0] == {"code": "9~13", "name": "Allahabad High Court"}
