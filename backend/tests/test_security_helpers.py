import pytest
from fastapi import HTTPException
from starlette.requests import Request

from app.api.v1 import api as api_module
from app.api.v1.api import _is_loopback, require_admin


def make_request(client_host: str, headers=None) -> Request:
    raw_headers = [
        (key.lower().encode(), value.encode())
        for key, value in (headers or {}).items()
    ]
    scope = {
        "type": "http",
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": "/api/settings",
        "raw_path": b"/api/settings",
        "query_string": b"",
        "headers": raw_headers,
        "client": (client_host, 1234),
        "server": ("testserver", 80),
    }
    return Request(scope)


def test_loopback_detection():
    assert _is_loopback("127.0.0.1") is True
    assert _is_loopback("::1") is True
    assert _is_loopback("203.0.113.10") is False


def test_admin_disabled_allows_loopback(monkeypatch):
    monkeypatch.setattr(api_module, "_ADMIN_TOKEN", "")
    require_admin(make_request("127.0.0.1"))


def test_admin_disabled_rejects_remote_even_with_spoofed_header(monkeypatch):
    monkeypatch.setattr(api_module, "_ADMIN_TOKEN", "")
    request = make_request(
        "203.0.113.10", {"X-Forwarded-For": "127.0.0.1"}
    )

    with pytest.raises(HTTPException) as exc:
        require_admin(request)

    assert exc.value.status_code == 403


def test_admin_token_must_match_exactly(monkeypatch):
    monkeypatch.setattr(api_module, "_ADMIN_TOKEN", "secret-token")

    with pytest.raises(HTTPException) as exc:
        require_admin(
            make_request("127.0.0.1", {"X-Admin-Token": "wrong"})
        )
    assert exc.value.status_code == 401

    require_admin(
        make_request("127.0.0.1", {"X-Admin-Token": "secret-token"})
    )
