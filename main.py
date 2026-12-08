#!/usr/bin/env python3
"""Task & Productivity Tracker - single entry point.

    python main.py              interactive menu (default)
    python main.py seed         regenerate the 90-task sample dataset
    python main.py analyze      print the Pandas report and save 5 charts
    python main.py demo         scripted walkthrough (used for output traces)
    python main.py export       export tasks to JSON
"""
import argparse
import logging
import sys

from taskmanager import TaskManager, TaskStorage
from taskmanager.analysis import format_report, load_dataframe, summarize
from taskmanager.cli import run
from taskmanager.config import CHART_DIR, DATA_FILE
from taskmanager.exceptions import TaskError
from taskmanager.sample_data import REFERENCE_TODAY, generate
from taskmanager.visualization import create_all_charts


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Task & Productivity Tracker")
    parser.add_argument("command", nargs="?", default="menu",
                        choices=["menu", "seed", "analyze", "demo", "export"])
    parser.add_argument("--data", default=str(DATA_FILE), help="path to the CSV data file")
    parser.add_argument("--today", default=None,
                        help=f"override today's date (YYYY-MM-DD); sample data uses {REFERENCE_TODAY}")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")

    try:
        if args.command == "seed":
            m = generate(args.data)
            print(f"Generated {len(m.tasks)} sample tasks in {args.data}")
        elif args.command == "analyze":
            today = args.today or REFERENCE_TODAY
            df = load_dataframe(args.data, today)
            summary = summarize(df)
            print(format_report(summary))
            print("\nCharts saved:")
            for p in create_all_charts(df, summary, CHART_DIR):
                print("  -", p.name)
        elif args.command == "demo":
            from demo import run_demo
            run_demo()
        elif args.command == "export":
            m = TaskManager(TaskStorage(args.data), today=args.today)
            print("Exported to", m.storage.export_json(m.tasks, str(args.data).replace(".csv", ".json")))
        else:
            run(TaskManager(TaskStorage(args.data), today=args.today))
    except TaskError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
