import fakeredis
import pytest
from fastapi.testclient import TestClient

from app.main import app, get_redis
from app.shortener import decode, encode


@pytest.fixture
def client():
    fake = fakeredis.FakeStrictRedis()
    app.dependency_overrides[get_redis] = lambda: fake
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_base62_roundtrip():
    for n in [0, 1, 61, 62, 12345, 9999999]:
        assert decode(encode(n)) == n


def test_shorten_then_redirect_and_count(client):
    r = client.post("/api/shorten", json={"url": "https://example.com/page"})
    assert r.status_code == 201
    code = r.json()["code"]

    # follow the short link twice, without auto-following the redirect
    for _ in range(2):
        resp = client.get(f"/{code}", follow_redirects=False)
        assert resp.status_code == 302
        assert resp.headers["location"] == "https://example.com/page"

    stats = client.get(f"/api/stats/{code}")
    assert stats.status_code == 200
    assert stats.json()["clicks"] == 2
    assert stats.json()["url"] == "https://example.com/page"


def test_unknown_code_404(client):
    assert client.get("/api/stats/nope").status_code == 404
    assert client.get("/zzz", follow_redirects=False).status_code == 404


def test_rejects_non_url(client):
    r = client.post("/api/shorten", json={"url": "not a url"})
    assert r.status_code == 422
