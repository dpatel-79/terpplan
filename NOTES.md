# API notes (Spring 2027)

Full download on 2026-12-23: 81 CMSC courses, 181 sections, about 20 seconds.
Meeting notes come from 55 of those sections (CMSC115, 122, 125, 131, 216,
298C, 320, 330, 351, 389A, 396H, 401, 425, 437), plus some from other departments.

## umd.io behavior
- `/courses` can filter by `dept_id`. `/courses/sections` can't: it ignores
  `dept_id` and returns other departments with no error.
  So we request sections one course at a time and check what comes back.
- Paging uses `page` and `per_page`. A page past the end returns [].
- 8 courses have no sections, so they can't be scheduled:
  CMSC298A, 498A, 499A, 798, 799, 818Y, 898, 899.

## Types
- `seats`, `open_seats`, `waitlist` and `credits` are strings, not numbers.
  `"24" > 0` raises TypeError in Python, so convert to int when loading.
- `instructors` is a list of names. It can be empty.

## Days and times
- Days are one string: "MWF", "TuTh", "MW", "F". Tu and Th are two letters,
  so the string can't be split one character at a time.
- Times look like "9:30am" and "12:15pm". As text, "9:30am" > "12:15pm",
  so convert to minutes since midnight.

## Meetings
- 42 of 55 sections have 2 meetings, usually lecture + discussion.
  A conflict check has to compare every meeting.
- `classtype` is empty for lectures, otherwise "Discussion" or "Lab" (CMSC437).
- An empty time can mean two different things:
  - room "ONLINE" = async, can't conflict (CMSC401 has a TuTh lecture + this)
  - room empty = time not announced, conflict unknown (seen in AMST857)
- Online does NOT mean no time: AMST628I is online on Tu, 6:00pm-8:45pm.

## Prereqs
- 47 of 81 courses have prereq text. 34 are null.
- Null does NOT always mean no prereqs. These 7 only list theirs in the
  description: CMSC298C, 298R, 389A, 498E, 498N, 498P, 498Y.
- Descriptions are messy: "Prerequisites:" or "PREREQUISITES:", and CMSC298R
  has the typo "CMSc132". Matching must ignore case.

Patterns, easiest to hardest:
1. One grade, several courses: C- in CMSC250 and CMSC216 (CMSC351)
2. Course requirement + department permission (CMSC420)
3. Course requirement OR being in a CS grad program (CMSC411)
4. Pick 1 from a list, combined with other requirements (CMSC427)
5. Nested AND/OR, plus AP or placement scores (CMSC132)
6. Not checkable by code: "or equivalent" (CMSC764), honors admission (CMSC396H)

- Permission and pattern 6 should return "needs review", not a guess.

## Matching names to PlanetTerp
- All 8 instructors of CMSC131, 216, 330, 351 match exactly.
- Capital letters can differ: umd.io has "Aaron Kyei-Asare",
  PlanetTerp has "Aaron Kyei-asare". Matching must ignore case.
- PlanetTerp repeats names in `professors`, so dedupe.
- CMSC330 lists both "Cliff Bakalian" and "Clifford Bakalian".
  Exact matching could miss some of his grades.

## Decisions
- Convert types, days and times once, when loading.
- Unknown days or times that don't make sense raise an error, not a silent guess.
- Fall back to the description when prereqs are null.
- Prereq result has 3 values: met / not met / needs review.