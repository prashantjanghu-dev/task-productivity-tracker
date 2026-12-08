# Task & Productivity Tracker

A single Python application that **manages tasks** (add / update / delete / search / display / save to CSV),
**analyses productivity with Pandas**, and **draws charts with Matplotlib**. It validates all input,
handles errors with custom exceptions, and ships with a 38-case automated test suite.

## Quick start
```bash
pip install -r requirements.txt     # pandas + matplotlib (Python 3.9+)
python main.py                      # interactive menu (uses data/tasks.csv)
```

| Command | What it does |
|---|---|
| `python main.py` | Interactive menu: add, view, search, update, complete, delete, report, charts, export |
| `python main.py seed` | Regenerate the reproducible 90-task sample dataset (`data/tasks.csv`) |
| `python main.py analyze` | Print the Pandas summary + insights and save 5 charts to `outputs/charts/` |
| `python main.py demo` | Scripted walkthrough incl. error handling (runs on a temp copy; your data is untouched) |
| `python main.py export` | Export tasks to JSON |
| `python -m unittest discover -s tests -v` | Run all 38 tests |

Options: `--data PATH` (use another CSV) and `--today YYYY-MM-DD` (override the date; the sample data
is dated for **2026-12-07**, so `analyze`/`demo` use that date for reproducible results).

## Project structure
```
main.py                  entry point (menu + sub-commands)
demo.py                  scripted demonstration
taskmanager/
  config.py              categories, priorities, limits, priority rules
  models.py              Task dataclass
  validation.py          input validators
  exceptions.py          TaskError, ValidationError, TaskNotFoundError, StorageError
  storage.py             CSV load/save (atomic), JSON export
  manager.py             add / update / delete / search / sort / display
  analysis.py            Pandas metrics, summary tables, insights
  visualization.py       5 Matplotlib charts
  cli.py                 interactive menu with retry-on-invalid-input
  sample_data.py         reproducible sample data generator
tests/                   unittest suites (validation, manager, storage, analysis)
data/tasks.csv           sample records (90 tasks)
docs/DESIGN.md           Phase 1 - system plan
docs/REPORT.md           Phase 5 - final report
outputs/charts/          5 PNG charts
outputs/traces/          text output traces (menu session, demo, tests, analysis)
outputs/screenshots/     PNG renderings of those traces
scripts/                 render_trace.py + the scripted menu input
```

## Reproducing the submitted evidence
```bash
python main.py seed
python main.py --data /tmp/s.csv --today 2026-12-07 < scripts/session_input.txt   # after: cp data/tasks.csv /tmp/s.csv
python main.py demo
python -m unittest discover -s tests -v
python main.py analyze
python scripts/render_trace.py          # rebuilds outputs/screenshots/*.png
```

## Phase mapping
| Phase | Where |
|---|---|
| 1 Design & planning | `docs/DESIGN.md`, `taskmanager/config.py` |
| 2 Implementation & storage | `taskmanager/manager.py`, `storage.py`, `validation.py`, `cli.py`, `data/tasks.csv` |
| 3 Analysis & visualization | `taskmanager/analysis.py`, `visualization.py`, `outputs/charts/` |
| 4 Testing & exceptions | `tests/`, `exceptions.py`, `outputs/traces/03_test_results.txt`, `02_scripted_demo.txt` |
| 5 Report & demo | `docs/REPORT.md`, `outputs/screenshots/`, this README |
