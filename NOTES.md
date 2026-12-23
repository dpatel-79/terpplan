# API notes (Spring 2027)

Full download on 2026-12-23: 81 CMSC courses, 181 sections, about 20 seconds.
Meeting and instructor notes come from 47 of those sections
(CMSC131, 216, 320, 330, 351, 389A, 425).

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
- `instructors` is a list of names.

## Days and times
- Days are one string: "MWF", "TuTh", "MW", "F". Tu and Th are two letters,
  so the string can't be split one character at a time.
- Times look like "9:30am" and "12:15pm". As text, "9:30am" > "12:15pm",
  so convert to minutes since midnight.

## Meetings
- 38 of 47 sections have 2 meetings (all of CMSC131, 216, 330): lecture + discussion.
  A conflict check has to compare every meeting.
- Lectures have an empty `classtype`; discussions say "Discussion".
- No missing days or times in these 47. The other sections are unchecked,
  so the code still has to handle missing values.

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
- PlanetTerp repeats names in `professors`, so dedupe.
- CMSC330 lists both "Cliff Bakalian" and "Clifford Bakalian".
  Exact matching could miss some of his grades.

## Decisions
- Convert types, days and times once, when loading.
- Fall back to the description when prereqs are null.
- Prereq result has 3 values: met / not met / needs review.