"""Download every CMSC course and section for one semester into data/raw/.

    python -m pipeline.fetch
"""
import json
import logging

from pipeline.client import ApiClient, ApiError
from pipeline.config import DEPARTMENT, RAW_DIR, SEMESTER, UMDIO_URL

log = logging.getLogger(__name__)

PAGE_SIZE = 100


def paginate(client, endpoint, **params):
    """Yield every item from a page/per_page endpoint until a short page comes back."""
    page = 1
    while True:
        items = client.get(endpoint, page=page, per_page=PAGE_SIZE, **params)
        yield from items
        if len(items) < PAGE_SIZE:
            return
        page += 1


def fetch_courses(client, department=DEPARTMENT, semester=SEMESTER):
    return list(paginate(client, "courses", dept_id=department, semester=semester))


def fetch_sections(client, course_id, semester=SEMESTER):
    """All sections of one course. Some courses have none, which returns []."""
    sections = list(paginate(client, "courses/sections", course_id=course_id, semester=semester))
    # umd.io silently ignores filters it doesn't know, so check what came back.
    wrong = [s["section_id"] for s in sections
             if s["course"] != course_id or s["semester"] != semester]
    if wrong:
        raise ApiError(f"Asked for {course_id} {semester}, got {wrong[:3]}")
    return sections


def save_json(data, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1))
    tmp.replace(path)  # atomic: never leaves a half-written file behind
    log.info("Wrote %s", path)


def main(client=None, out_dir=RAW_DIR):
    client = client or ApiClient(UMDIO_URL)

    courses = fetch_courses(client)
    log.info("Fetched %d courses", len(courses))

    sections = []
    for i, course in enumerate(courses, start=1):
        sections.extend(fetch_sections(client, course["course_id"]))
        if i % 20 == 0:
            log.info("Sections: %d/%d courses done", i, len(courses))
    log.info("Fetched %d sections", len(sections))

    save_json(courses, out_dir / "courses.json")
    save_json(sections, out_dir / "sections.json")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)-7s %(message)s",
                        datefmt="%H:%M:%S")
    main()