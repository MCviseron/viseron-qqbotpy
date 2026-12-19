"""Offline tests for the HTTP retry policy (platform docs 2026-12-18).

Retryable: err_code 50000000-59999999 (server error, exponential backoff with
jitter) and 40011027 (access token invalid/expired: refresh then retry).
Everything else must surface immediately without retrying.
"""

from __future__ import annotations

import pytest

from viseron_qqbotpy.errors import APIError, ServerError
from viseron_qqbotpy.http import HTTPClient, Route


class _FakeResponse:
    def __init__(self, status: int, body: dict):
        self.status = status
        self._body = body
        self.headers = {"content-type": "application/json"}
        self.request_info = type("RI", (), {"url": "https://api.bot.qq.com/test"})()

    async def json(self):
        return self._body

    async def text(self):
        return str(self._body)

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False


class _FakeSession:
    def __init__(self, responses):
        self._responses = list(responses)
        self.calls = 0
        self.closed = False

    def request(self, method, url, **kwargs):
        self.calls += 1
        return self._responses.pop(0)


class _FakeToken:
    def __init__(self):
        self.refreshed = 0

    async def get_access_token(self):
        return "tok"

    async def refresh(self):
        self.refreshed += 1
        return "tok2"


def _client(session, token):
    client = HTTPClient(token, session=session)
    client._owns_session = False
    return client


@pytest.mark.asyncio
async def test_server_error_is_retried_then_succeeds(monkeypatch):
    sleeps = []

    async def fake_sleep(delay):
        sleeps.append(delay)

    monkeypatch.setattr("viseron_qqbotpy.http.asyncio.sleep", fake_sleep)

    session = _FakeSession(
        [
            _FakeResponse(500, {"err_code": 50000000, "message": "server error"}),
            _FakeResponse(200, {"ok": True}),
        ]
    )
    token = _FakeToken()
    client = _client(session, token)

    result = await client.request(Route("GET", "/test"))

    assert result == {"ok": True}
    assert session.calls == 2
    assert len(sleeps) == 1
    assert sleeps[0] > 0


@pytest.mark.asyncio
async def test_token_invalid_refreshes_and_retries(monkeypatch):
    async def fake_sleep(delay):
        raise AssertionError("40011027 must refresh, not sleep")

    monkeypatch.setattr("viseron_qqbotpy.http.asyncio.sleep", fake_sleep)

    session = _FakeSession(
        [
            _FakeResponse(401, {"err_code": 40011027, "message": "token invalid"}),
            _FakeResponse(200, {"ok": True}),
        ]
    )
    token = _FakeToken()
    client = _client(session, token)

    result = await client.request(Route("GET", "/test"))

    assert result == {"ok": True}
    assert session.calls == 2
    assert token.refreshed == 1


@pytest.mark.asyncio
async def test_non_retryable_error_is_not_retried(monkeypatch):
    async def fake_sleep(delay):
        raise AssertionError("non-retryable error must not sleep")

    monkeypatch.setattr("viseron_qqbotpy.http.asyncio.sleep", fake_sleep)

    session = _FakeSession([_FakeResponse(400, {"err_code": 40011028, "message": "not found"})])
    token = _FakeToken()
    client = _client(session, token)

    with pytest.raises(APIError) as exc_info:
        await client.request(Route("GET", "/test"))

    assert exc_info.value.code == 40011028
    assert session.calls == 1
    assert token.refreshed == 0


@pytest.mark.asyncio
async def test_retry_gives_up_after_max_attempts(monkeypatch):
    async def fake_sleep(delay):
        return None

    monkeypatch.setattr("viseron_qqbotpy.http.asyncio.sleep", fake_sleep)

    responses = [_FakeResponse(500, {"err_code": 50000000, "message": "down"}) for _ in range(10)]
    session = _FakeSession(responses)
    token = _FakeToken()
    client = _client(session, token)

    with pytest.raises(ServerError):
        await client.request(Route("GET", "/test"))

    # initial + 2 retries, then the 3rd failure is raised
    assert session.calls == 3
