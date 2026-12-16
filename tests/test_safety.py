import pytest

from downloader import check_url, UnsafeURLError


@pytest.mark.parametrize("url", [
    "file:///etc/passwd",
    "ftp://example.com/video.mp4",
    "javascript:alert(1)",
    "http://localhost/video",
    "http://127.0.0.1:8080/x",
    "http://192.168.1.10/cam",
    "http://169.254.169.254/latest/meta-data",
    "",
    "not a link",
])
def test_blocks_unsafe_links(url):
    with pytest.raises(UnsafeURLError):
        check_url(url)


def test_allows_public_link(monkeypatch):
    # Pretend example.com resolves to a public address (no network needed).
    import socket
    monkeypatch.setattr(socket, "getaddrinfo",
                        lambda *a, **k: [(None, None, None, "", ("93.184.215.14", 0))])
    assert check_url(" https://example.com/video ") == "https://example.com/video"


def test_web_page_blocks_unsafe_link():
    from app import app
    client = app.test_client()
    assert client.get("/").status_code == 200
    r = client.post("/", data={"url": "http://127.0.0.1/x", "mode": "video"})
    assert r.status_code == 400 and b"Blocked" in r.data
    assert client.get("/file/..%2F..%2Fetc%2Fpasswd").status_code == 404
