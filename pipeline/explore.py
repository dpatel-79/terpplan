"""Save small real samples from both APIs and print what looks odd.

    python -m pipeline.explore                      # default courses
    python -m pipeline.explore CMSC416 CMSC498A     # pick your own
"""
import json
import sys
import time

import requests

from pipeline.config import (DEPARTMENT, PLANETTERP_URL, SAMPLES_DIR,
                             SEMESTER, UMDIO_URL)

DEFAULT_COURSES = ["CMSC131", "CMSC216", "CMSC330", "CMSC351"]


def get(url, **params):
    """Bare-bones GET for quick exploring. Real code uses pipeline/client.py."""
    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()
    time.sleep(0.25)  # be polite to free student-run APIs
    return resp.json()


def save_sample(name, data, out_dir=SAMPLES_DIR):
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{name}.json").write_text(json.dumps(data, indent=2))


def prereq_texts(courses):
    """{course_id: prereq text} for courses that have any."""
    found = {}
    for course in courses:
        text = (course.get("relationships") or {}).get("prereqs")
        if text:
            found[course["course_id"]] = text
    return found


def section_oddities(section):
    """List the ways a section breaks the 'one meeting with a clear time' ideal."""
    meetings = section.get("meetings") or []
    odd = []
    if not meetings:
        odd.append("no meetings")
    if len(meetings) > 1:
        odd.append(f"{len(meetings)} meetings")
    if any(not m.get("days") or not m.get("start_time") for m in meetings):
        odd.append("missing days or time")
    if not section.get("instructors"):
        odd.append("no instructor")
    return odd


def main(course_ids=None):
    course_ids = course_ids or DEFAULT_COURSES

    courses = get(f"{UMDIO_URL}/courses", dept_id=DEPARTMENT, semester=SEMESTER, per_page=100)
    save_sample("courses", courses)
    prereqs = prereq_texts(courses)
    print(f"{len(courses)} {DEPARTMENT} courses in {SEMESTER}, {len(prereqs)} with prereqs\n")
    for course_id, text in prereqs.items():
        print(f"  {course_id}: {text}")

    for course_id in course_ids:
        sections = get(f"{UMDIO_URL}/courses/sections", course_id=course_id,
                       semester=SEMESTER, per_page=100)
        save_sample(f"sections_{course_id}", sections)
        print(f"\n{course_id}: {len(sections)} sections")
        for section in sections:
            odd = section_oddities(section)
            if odd:
                print(f"  {section['section_id']}: {', '.join(odd)}")

    course_id = course_ids[0]
    save_sample(f"pt_course_{course_id}", get(f"{PLANETTERP_URL}/course", name=course_id))
    save_sample(f"pt_grades_{course_id}", get(f"{PLANETTERP_URL}/grades", course=course_id))
    print(f"\nSaved samples to {SAMPLES_DIR}")


if __name__ == "__main__":
    main(sys.argv[1:])