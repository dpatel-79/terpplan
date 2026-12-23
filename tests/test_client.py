import pytest
import requests

from pipeline.client import ApiClient, ApiError
from tests.fakes import FakeResponse, FakeSession


def make_client(handler, sleep=lambda s: None):
    return ApiClient("https://api.test/v1", min_interval=0, session=FakeSession(handler), sleep=sleep)


def test_returns_json():
    client = make_client(lambda ep, p: FakeResponse(200, [1, 2]))
    assert client.get("courses", dept_id="CMSC") == [1, 2]
    assert client.session.calls == [("courses", {"dept_id": "CMSC"})]


def test_retries_with_growing_waits_then_succeeds():
    responses = iter([FakeResponse(503), FakeResponse(429), FakeResponse(200, [1])])
    waits = []
    client = make_client(lambda ep, p: next(responses), sleep=waits.append)
    assert client.get("courses") == [1]
    assert waits == [1, 2]


def test_network_error_is_retried():
    attempts = []

    def flaky(endpoint, params):
        attempts.append(1)
        if len(attempts) == 1:
            raise requests.ConnectionError("dropped")
        return FakeResponse(200, ["ok"])

    assert make_client(flaky).get("courses") == ["ok"]


def test_bad_request_is_not_retried():
    client = make_client(lambda ep, p: FakeResponse(400))
    with pytest.raises(ApiError):
        client.get("courses")
    assert len(client.session.calls) == 1


def test_gives_up_after_max_retries():
    client = make_client(lambda ep, p: FakeResponse(500))
    with pytest.raises(ApiError):
        client.get("courses")
    assert len(client.session.calls) == client.max_retries + 1