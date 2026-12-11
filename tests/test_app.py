import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app

LONG_URL = "https://example.com/some/very/long/path"


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Give every test its own empty database.
    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "test.db"))
    database.init_db()
    return TestClient(app)


def shorten(client, url=LONG_URL):
    return client.post("/api/links", json={"url": url})


def test_create_link(client):
    response = shorten(client)
    assert response.status_code == 201

    link = response.json()
    assert link["url"] == LONG_URL
    assert len(link["code"]) == database.CODE_LENGTH
    assert link["short_url"].endswith(link["code"])
    assert link["clicks"] == 0
    assert link["created_at"]


def test_invalid_url_is_rejected(client):
    assert shorten(client, "not a url").status_code == 422
    assert shorten(client, "javascript:alert(1)").status_code == 422


def test_redirect_counts_clicks(client):
    code = shorten(client).json()["code"]

    response = client.get(f"/{code}", follow_redirects=False)
    assert response.status_code == 302
    assert response.headers["location"] == LONG_URL

    client.get(f"/{code}", follow_redirects=False)
    assert client.get(f"/api/links/{code}").json()["clicks"] == 2


def test_unknown_code(client):
    assert client.get("/nothing").status_code == 404
    assert client.get("/api/links/nothing").status_code == 404


def test_newest_links_are_listed_first(client):
    shorten(client, "https://example.com/1")
    shorten(client, "https://example.com/2")

    links = client.get("/api/links").json()
    assert [link["url"] for link in links] == [
        "https://example.com/2",
        "https://example.com/1",
    ]
