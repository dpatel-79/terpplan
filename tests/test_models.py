import json

import pytest

from pipeline import models
from pipeline.config import SAMPLES_DIR
from pipeline.models import Course, Meeting, Section, parse_days, parse_time


def raw_meeting(days="TuTh", start="11:00am", end="12:15pm", classtype="", building="IRB", room="0324"):
    return {"days": days, "start_time": start, "end_time": end,
            "classtype": classtype, "building": building, "room": room}


ONLINE_ASYNC = raw_meeting(days="", start="", end="", building="", room="ONLINE")
TBA = raw_meeting(days="", start="", end="", building="", room="")


def raw_section(*meetings):
    return {"section_id": "CMSC999-0101", "course": "CMSC999", "semester": "202701",
            "instructors": ["A"], "seats": "30", "open_seats": "4", "waitlist": "0",
            "meetings": list(meetings)}


@pytest.mark.parametrize("text, expected", [
    ("MWF", ("M", "W", "F")),
    ("TuTh", ("Tu", "Th")),
    ("F", ("F",)),
    ("", ()),
])
def test_parse_days(text, expected):
    assert parse_days(text) == expected


def test_parse_days_rejects_unknown_text():
    with pytest.raises(ValueError):
        parse_days("MXF")


@pytest.mark.parametrize("text, expected", [
    ("9:30am", 570),
    ("12:00pm", 720),   # noon
    ("12:15pm", 735),
    ("1:30pm", 810),
    ("", None),
])
def test_parse_time(text, expected):
    assert parse_time(text) == expected


def test_meeting_ending_before_it_starts_is_rejected():
    with pytest.raises(ValueError):
        Meeting.from_raw(raw_meeting(start="2:00pm", end="1:00pm"))


def test_blank_classtype_means_lecture():
    assert Meeting.from_raw(raw_meeting()).kind == "Lecture"
    assert Meeting.from_raw(raw_meeting(classtype="Lab")).kind == "Lab"


def test_online_class_with_a_set_time_still_has_a_time():
    meeting = Meeting.from_raw(raw_meeting(building="", room="ONLINE"))
    assert meeting.is_online and meeting.has_time and not meeting.is_async


@pytest.mark.parametrize("meetings, expected", [
    ([raw_meeting()], "fully timed"),
    ([raw_meeting(), ONLINE_ASYNC], "timed + async part"),   # like CMSC401
    ([ONLINE_ASYNC], "fully async"),
    ([raw_meeting(), TBA], "time unknown"),
    ([], "time unknown"),
])
def test_describe_time(meetings, expected):
    assert models.describe_time(Section.from_raw(raw_section(*meetings))) == expected


def test_section_numbers_are_ints():
    section = Section.from_raw(raw_section(raw_meeting()))
    assert (section.seats, section.open_seats, section.waitlist) == (30, 4, 0)


def test_all_sample_courses_convert():
    courses = {c.course_id: c for c in models.load(Course, SAMPLES_DIR / "courses.json")}
    assert courses["CMSC351"].level == 300
    assert courses["CMSC351"].credits == 3
    assert courses["CMSC498N"].prereqs is None


@pytest.mark.parametrize("path", sorted(SAMPLES_DIR.glob("sections_*.json")), ids=lambda p: p.stem)
def test_all_sample_sections_convert(path):
    sections = models.load(Section, path)
    assert len(sections) == len(json.loads(path.read_text()))
    assert all(models.describe_time(s) == "fully timed" for s in sections)