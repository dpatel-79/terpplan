# TerpPlan Roadmap

## Part 1: Data (Python)
- [ ] 1. Project scaffold + explore both APIs, save samples
- [ ] 2. umd.io client: pagination, rate limiting, retries
- [ ] 3. Data models: times to minutes, TBA/online, discussions
- [ ] 4. Save a full semester snapshot
- [ ] 5. `search_sections` tool: filter by level, time, days, seats
- [ ] 6. Reuse TerpMatch PlanetTerp client + caching

## Part 2: Deterministic logic (Python)
- [ ] 7. `get_course_stats` tool: average GPA, ratings, name matching
- [ ] 8. Prereq parser: course codes, AND/OR, minimum grades
- [ ] 9. Prereq parser: odd wordings + `check_prereqs` tool
- [ ] 10. `validate_schedule` tool: time conflicts, duplicates
- [ ] 11. Validate prereqs + user constraints, specific errors

## Part 3: Agent & API
- [ ] 12. One LLM call with one tool
- [ ] 13. Full agent loop with all four tools
- [ ] 14. Enforce validation before any answer
- [ ] 15. Structured output, reasons, impossible requests
- [ ] 16. FastAPI endpoint + cost/latency logging

## Part 4: Evals
- [ ] 17. First 25 test requests
- [ ] 18. Next 25 + hand-labeled prereqs
- [ ] 19. Eval script and results table
- [ ] 20. Fix top failures, rerun

## Part 5: Frontend & ship
- [ ] 21. Request form
- [ ] 22. Weekly calendar view
- [ ] 23. Deploy, rate limiting, spending cap
- [ ] 24. README: architecture diagram, eval results
- [ ] 25. Demo video + mock interview