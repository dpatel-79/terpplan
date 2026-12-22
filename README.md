# TerpPlan

Describe the semester you want; an LLM agent returns a conflict-free UMD CS schedule with reasons.

Data comes from [umd.io](https://beta.umd.io/) (sections, prereqs) and the [PlanetTerp API](https://planetterp.com/api/) (grades, ratings).

## Project layout

```
pipeline/       Python data code (fetch -> clean -> snapshot)
data/samples/   Small real API responses
tests/          Pytest suite
```

See [ROADMAP.md](ROADMAP.md) for progress.