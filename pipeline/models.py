"""Clean, typed versions of umd.io courses and sections.

Raw data is strings like "9:30am" and "TuTh". Everything is converted once,
here, so the rest of the code can compare plain numbers.

    python -m pipeline.models     # check that every downloaded section converts
"""
from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime

from pipeline.config import RAW_DIR

DAY_PATTERN = re.compile(r"M|Tu|W|Th|F|Sa|Su")


def parse_days(text):
    """'TuTh' -> ('Tu', 'Th'). Empty text -> ()."""
    text = text or ""
    days = tuple(DAY_PATTERN.findall(text))
    if "".join(days) != text:
        raise ValueError(f"Unknown days: {text!r}")
    return days


def parse_time(text):
    """'1:30pm' -> 810 (minutes since midnight). Empty text -> None."""
    if not text:
        return None
    t = datetime.strptime(text, "%I:%M%p")
    return t.hour * 60 + t.minute


@dataclass(frozen=True)
class Meeting:
    days: tuple
    start: int | None  # minutes since midnight
    end: int | None
    kind: str          # "Lecture", "Discussion" or "Lab"
    building: str
    room: str

    @property
    def has_time(self):
        return bool(self.days) and self.start is not None and self.end is not None

    @property
    def is_online(self):
        return self.room == "ONLINE"

    @property
    def is_async(self):
        """Online with no set time, so it can't conflict with anything."""
        return self.is_online and not self.has_time

    @property
    def is_tba(self):
        """Time not announced, so we can't say whether it conflicts."""
        return not self.is_online and not self.has_time

    @classmethod
    def from_raw(cls, raw):
        meeting = cls(
            days=parse_days(raw["days"]),
            start=parse_time(raw["start_time"]),
            end=parse_time(raw["end_time"]),
            kind=raw["classtype"] or "Lecture",  # umd.io leaves lectures blank
            building=raw["building"] or "",
            room=raw["room"] or "",
        )
        if meeting.has_time and meeting.end <= meeting.start:
            raise ValueError(f"Meeting ends before it starts: {raw}")
        return meeting


@dataclass(frozen=True)
class Section:
    section_id: str
    course_id: str
    semester: str
    instructors: tuple
    seats: int
    open_seats: int
    waitlist: int
    meetings: tuple

    @property
    def has_unknown_time(self):
        return not self.meetings or any(m.is_tba for m in self.meetings)

    @classmethod
    def from_raw(cls, raw):
        return cls(
            section_id=raw["section_id"],
            course_id=raw["course"],
            semester=raw["semester"],
            instructors=tuple(raw["instructors"]),
            seats=int(raw["seats"]),
            open_seats=int(raw["open_seats"]),
            waitlist=int(raw["waitlist"]),
            meetings=tuple(Meeting.from_raw(m) for m in raw["meetings"]),
        )


@dataclass(frozen=True)
class Course:
    course_id: str
    semester: str
    name: str
    credits: int
    description: str
    prereqs: str | None  # raw text; None doesn't always mean "no prereqs"
    restrictions: str | None

    @property
    def level(self):
        """'CMSC351' -> 300"""
        return int(re.search(r"\d", self.course_id).group()) * 100

    @classmethod
    def from_raw(cls, raw):
        relationships = raw["relationships"]
        return cls(
            course_id=raw["course_id"],
            semester=raw["semester"],
            name=raw["name"],
            credits=int(raw["credits"]),
            description=raw["description"] or "",
            prereqs=relationships["prereqs"],
            restrictions=relationships["restrictions"],
        )


def load(model, path):
    """Read a JSON list and convert every item to `model`."""
    return [model.from_raw(item) for item in json.loads(path.read_text())]


def describe_time(section):
    if section.has_unknown_time:
        return "time unknown"
    if all(m.is_async for m in section.meetings):
        return "fully async"
    if any(m.is_async for m in section.meetings):
        return "timed + async part"
    return "fully timed"


def main(raw_dir=RAW_DIR):
    courses = load(Course, raw_dir / "courses.json")
    sections = load(Section, raw_dir / "sections.json")
    print(f"Converted {len(courses)} courses and {len(sections)} sections\n")

    for label, count in Counter(describe_time(s) for s in sections).most_common():
        print(f"  {label}: {count}")

    print("\nNot fully timed:")
    for section in sections:
        label = describe_time(section)
        if label != "fully timed":
            print(f"  {section.section_id}: {label}")


if __name__ == "__main__":
    main()