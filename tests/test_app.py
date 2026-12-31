import pytest
from app import app

def get(**params):
    return app.test_client().get("/api/search", query_string=params)

@pytest.mark.parametrize("query,expected", [
    ("blupek chemcals", "Bluepeak Chemicals Private Limited"),
    ("Bluepeek Chemicals (P) Ltd.", "Bluepeak Chemicals Private Limited"),
    ("chemicals bluepeak", "Bluepeak Chemicals Private Limited"),
    ("Everline Foods", "Quillon Agro India Private Limited"),
    ("U91543WB1991PTC100411", "Quillon Agro India Private Limited"),
    ("u91543 wb1991 ptc100411", "Quillon Agro India Private Limited"),
])
def test_finds_company(query, expected):
    assert expected in [c["name"] for c in get(q=query).get_json()["results"]]

def test_filters():
    rows = get(state="Telangana", status="Active").get_json()["results"]
    assert rows and all(r["state"] == "Telangana" and r["status"] == "Active" for r in rows)

def test_paging():
    first, second = get().get_json(), get(offset=20).get_json()
    assert first["total"] == 600 and len(first["results"]) == 20
    assert first["results"][0]["number"] != second["results"][0]["number"]

@pytest.mark.parametrize("query", ["x" * 101, "!!!", "a"])
def test_bad_input(query):
    res = get(q=query)
    assert res.status_code == 400 and res.get_json()["error"]

def test_no_match():
    assert get(q="zzzz qqqq").get_json()["total"] == 0

def test_bad_offset_is_ignored():
    assert get(offset="abc").status_code == 200
