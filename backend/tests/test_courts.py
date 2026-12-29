from app.loader.courts import COURTS, s3_code


def test_there_are_25_courts():
    assert len(COURTS) == 25
    assert len(set(COURTS.values())) == 25


def test_s3_code():
    assert s3_code("11~24") == "11_24"
