import json

import pytest

from pipeline import fetch
from pipeline.client import ApiClient, ApiError
from pipeline.config import SAMPLES_DIR
from tests.fakes import FakeResponse, FakeSession


def make_client(handler):
    return ApiClient("https://api.test/v1", min_interval=0,
                     session=FakeSession(handler), sleep=lambda s: None)


def paged(items):
    """Handler that serves `items` using the request's page/per_page."""
    def handler(endpoint, params):
        start = (params["page"] - 1) * params["per_page"]
        return FakeResponse(200, items[start:start + params["per_page"]])
    return handler


def load_sample(name):
    return json.loads((SAMPLES_DIR / f"{name}.json").read_text())


def test_paginate_walks_all_pages():
    client = make_client(paged(list(range(250))))
    assert list(fetch.paginate(client, "courses")) == list(range(250))
    assert [p["page"] for _, p in client.session.calls] == [1, 2, 3]


def test_paginate_exact_multiple_makes_one_extra_call():
    client = make_client(paged(list(range(200))))
    assert len(list(fetch.paginate(client, "courses"))) == 200
    assert len(client.session.calls) == 3  # last call returns []


def test_fetch_sections_on_real_sample():
    client = make_client(paged(load_sample("sections_CMSC216")))
    sections = fetch.fetch_sections(client, "CMSC216")
    assert sections and all(s["course"] == "CMSC216" for s in sections)


def test_course_without_sections_returns_empty_list():
    assert fetch.fetch_sections(make_client(paged([])), "CMSC499A") == []


def test_fetch_sections_rejects_wrong_course():
    client = make_client(paged(load_sample("sections_CMSC216")))
    with pytest.raises(ApiError):
        fetch.fetch_sections(client, "CMSC351")


def test_main_writes_both_files(tmp_path):
    def handler(endpoint, params):
        if endpoint == "courses":
            return FakeResponse(200, [{"course_id": "CMSC216"}, {"course_id": "CMSC351"}])
        return FakeResponse(200, load_sample(f"sections_{params['course_id']}"))

    fetch.main(client=make_client(handler), out_dir=tmp_path)
    courses = json.loads((tmp_path / "courses.json").read_text())
    sections = json.loads((tmp_path / "sections.json").read_text())
    assert len(courses) == 2
    assert {s["course"] for s in sections} == {"CMSC216", "CMSC351"}