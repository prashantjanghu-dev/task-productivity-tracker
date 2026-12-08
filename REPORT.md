# Task & Productivity Tracker - Final Report

## 1. Objective
Build one Python application that stores tasks, manages them through add/update/delete/search/display,
analyses productivity with Pandas, charts completion trends, and handles errors robustly.

## 2. What was built
A modular package (`taskmanager/`) with a menu-driven CLI (`main.py`), CSV storage, input validation,
custom exceptions, Pandas analysis, five Matplotlib charts, and 38 automated tests. The sample
dataset has **90 tasks over 12 weeks (14 Sep - 7 Dec 2026)**, generated reproducibly (seed 42).

## 3. Results (from `outputs/traces/04_analysis_report.txt`)
| Metric | Value |
|---|---|
| Tasks / completed | 90 / 69 (**76.7%**) |
| In progress / pending | 6 / 15 |
| On-time completion rate | **72.5%** |
| Overdue open tasks | 21 |
| Avg days to complete | 3.01 |
| Time logged | 6,245 min (104.1 h) |
| Productivity score | **75.4 / 100** |

**By category:** Study is strongest (91.7% completed), then Finance (90.0%) and Personal (84.6%); Work
(70.8%) and Other (71.4%) sit in the middle; **Health is weakest (41.7%)** and also slowest (4.6 days avg).

**Insights**
1. Health tasks are the main weakness: fewer than half are finished and Work and Health together hold 14 of the 21 overdue open tasks (7 each).
2. Monday is the busiest completion day (24 of 69); only 3 completions fell on weekends - work is done in weekday bursts.
3. Actual time is **1.15x** the estimate: effort is under-estimated by about 15%.
4. Completion is *not* faster for High priority (3.0 days vs 2.5 for Low) - priority labels are not changing behaviour, so the
   priority rules deserve review.
5. Weekly completions drop from 6.2/week to 4.6/week in the second half. Caution: recent tasks have had less time to
   finish, so part of this decline is a measurement effect, not only a real slowdown.

### Charts (`outputs/charts/`)
1. `01_weekly_trend.png` - created vs completed per week (trend)
2. `02_category_status.png` - stacked status by category
3. `03_priority_completion.png` - completion rate by priority
4. `04_weekday_productivity.png` - completions by weekday
5. `05_estimate_vs_actual.png` - estimate accuracy scatter

## 4. Testing and exception handling
`python -m unittest discover -s tests -v` -> **38 tests, all pass** (`outputs/traces/03_test_results.txt`).

| Input type | Examples tested | Result |
|---|---|---|
| Valid | trimmed title, case-insensitive category, leap day 2028-02-29, CSV special characters/Unicode | accepted |
| Invalid | empty title, category "Gaming", date 2026-02-30 / 07-12-2026, minutes "abc", ID "abc", unknown task 9999 | rejected with a clear message, data unchanged |
| Boundary | title 100 vs 101 chars, minutes 1 / 1440 / 0 / 1441, due date = created date vs one day earlier, priority thresholds at 1 and 3 days | handled exactly at the limit |

Error management: a custom hierarchy (`ValidationError`, `TaskNotFoundError`, `StorageError`); the CLI re-prompts
on bad input instead of crashing; updates are all-or-nothing; saves are atomic; corrupted CSV rows are skipped
and reported; closed input (Ctrl-D) saves and exits cleanly. See `outputs/traces/02_scripted_demo.txt`
and `01_interactive_session.txt` for live examples.

## 5. Evidence
Screenshots in `outputs/screenshots/` (menu session, scripted demo, test run, analysis report) and the matching
raw text in `outputs/traces/`.

## 6. Limitations and future work
- Sample data is synthetic (patterns were seeded), so the insights demonstrate the method rather than a real person's habits.
- Single-user CSV; no reminders. Future: recurring tasks, due-date reminders, a web or GUI front end, SQLite storage.

## 7. Originality
All code, the priority rule, the productivity-score formula and the data generator were written for this project.
