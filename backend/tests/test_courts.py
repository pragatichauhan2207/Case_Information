from app.loader.courts import COURTS


def test_there_are_25_courts():
    assert len(COURTS) == 25
    assert len(set(COURTS.values())) == 25
