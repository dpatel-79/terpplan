import json

from pipeline.explore import prereq_texts, save_sample, section_oddities

LECTURE = {"days": "TuTh", "start_time": "11:00am", "end_time": "12:15pm", "classtype": ""}
DISCUSSION = {"days": "MW", "start_time": "9:00am", "end_time": "9:50am", "classtype": "Discussion"}


def test_prereq_texts_skips_missing():
    courses = [
        {"course_id": "CMSC351", "relationships": {"prereqs": "Minimum grade of C- in CMSC250."}},
        {"course_id": "CMSC122", "relationships": {"prereqs": None}},
        {"course_id": "CMSC100"},
    ]
    assert prereq_texts(courses) == {"CMSC351": "Minimum grade of C- in CMSC250."}


def test_normal_section_has_no_oddities():
    assert section_oddities({"meetings": [LECTURE], "instructors": ["A"]}) == []


def test_lecture_plus_discussion_is_flagged():
    section = {"meetings": [LECTURE, DISCUSSION], "instructors": ["A"]}
    assert section_oddities(section) == ["2 meetings"]


def test_missing_time_and_instructor_are_flagged():
    section = {"meetings": [{"days": "", "start_time": ""}], "instructors": []}
    assert section_oddities(section) == ["missing days or time", "no instructor"]


def test_save_sample_round_trips(tmp_path):
    save_sample("x", [{"a": 1}], out_dir=tmp_path / "new")
    assert json.loads((tmp_path / "new" / "x.json").read_text()) == [{"a": 1}]