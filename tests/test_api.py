import pytest
from fastapi.testclient import TestClient

from backend.main import INDEX_STATUS, app, index_photos

client = TestClient(app)

@pytest.fixture
def built_empty_index():
    """Index the empty test album (see conftest.py) the way the deploy build does."""
    saved = dict(INDEX_STATUS)
    try:
        index_photos()
        yield
    finally:
        INDEX_STATUS.update(saved)

def test_health_returns_album_state():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "photos_indexed" in data
    assert "admin_configured" in data
    assert "models_ready" not in data

def test_gallery_is_paginated_and_empty_safe(built_empty_index):
    response = client.get("/api/gallery?page=1&page_size=24")
    assert response.status_code == 200
    data = response.json()
    assert data["results"] == []
    assert data["total"] == 0
    assert data["categories"] == []
    assert (data["page"], data["page_size"]) == (1, 24)

def test_gallery_is_unavailable_until_the_index_is_built(monkeypatch):
    # The gallery never serves a partial album: the home page polls /api/health
    # until index_complete is true and only then asks for /api/gallery.
    monkeypatch.setitem(INDEX_STATUS, "complete", False)
    response = client.get("/api/gallery?page=1&page_size=24")
    assert response.status_code == 503
    assert response.json() == {"detail": "gallery_indexing"}

def test_admin_fails_closed_without_token():
    response = client.post("/api/admin/index", json={"confirm_gallery_scan": True})
    assert response.status_code in {401, 503}

def test_frontend_pages_are_served():
    home = client.get("/")
    assert home.status_code == 200
    assert "Álbum de Fotografias" in home.text
    assert "Caminhada do Amor" in home.text
    # The music player builds its YouTube iframe in JavaScript
    # ("https://www.youtube-nocookie.com/embed/" + track id, tracks in MUSIC_PLAYLIST),
    # so check the player container, the embed URL and the opening track separately.
    assert 'id="videoFrame"' in home.text
    assert "youtube-nocookie.com/embed/" in home.text
    assert "HBCcpKBPhYM" in home.text
    assert client.get("/admin.html").status_code == 200
    assert client.get("/privacy.html").status_code == 200

def test_face_search_endpoint_is_not_exposed():
    response = client.post("/api/search", data={"consent": "true"}, files={"file": ("face.jpg", b"not-an-image", "image/jpeg")})
    assert response.status_code == 404
