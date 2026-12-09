from fastapi.testclient import TestClient

from shortener import app, links

client = TestClient(app)


def setup_function():
    links.clear()   # fresh state before each test


def test_create_and_redirect():
    r = client.post("/links", json={"url": "https://www.python.org"})
    assert r.status_code == 201
    code = r.json()["code"]

    # follow_redirects=False so we can inspect the 307 itself
    r = client.get(f"/{code}", follow_redirects=False)
    assert r.status_code == 307
    assert r.headers["location"] == "https://www.python.org/"

    stats = client.get(f"/links/{code}/stats").json()
    assert stats["clicks"] == 1


def test_invalid_url():
    r = client.post("/links", json={"url": "not-a-url"})
    assert r.status_code == 422


def test_unknown_code():
    r = client.get("/doesnotexist", follow_redirects=False)
    assert r.status_code == 404