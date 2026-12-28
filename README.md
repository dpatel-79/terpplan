# TerpPlan

Describe the semester you want; an LLM agent returns a conflict-free UMD CS schedule with reasons.

Data comes from [umd.io](https://beta.umd.io/) (sections, prereqs) and the [PlanetTerp API](https://planetterp.com/api/) (grades, ratings).

## Project layout

```
pipeline/       Python data code (fetch -> clean -> snapshot)
data/samples/   Small real API responses
tests/          Pytest suite
```

See [ROADMAP.md](ROADMAP.md) for progress and [NOTES.md](NOTES.md) for what we learned about the data.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest
```

## Get the data

```bash
python -m pipeline.fetch     # download all CMSC courses and sections
python -m pipeline.models    # check that everything converts cleanly
```