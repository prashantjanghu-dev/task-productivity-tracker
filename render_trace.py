"""Render a text trace as a terminal-style PNG 'screenshot' (for the submission)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def render(txt_path, png_path, max_lines=60, title=None):
    lines = Path(txt_path).read_text(encoding="utf-8").splitlines()
    if len(lines) > max_lines:
        lines = lines[:max_lines - 1] + [f"... ({len(lines) - max_lines + 1} more lines in {Path(txt_path).name})"]
    fig_h = max(2.5, 0.19 * len(lines) + 0.9)
    fig = plt.figure(figsize=(11, fig_h), facecolor="#1e1e1e")
    fig.text(0.01, 1 - 0.35 / fig_h, title or Path(txt_path).name, color="#9cdcfe",
             family="monospace", fontsize=9, va="top")
    fig.text(0.01, 1 - 0.75 / fig_h, "\n".join(lines), color="#dcdcdc",
             family="monospace", fontsize=7.5, va="top", linespacing=1.25)
    fig.savefig(png_path, dpi=120, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "outputs"
    jobs = [("01_interactive_session", 70), ("02_scripted_demo", 70),
            ("03_test_results", 60), ("04_analysis_report", 60)]
    for name, n in jobs:
        render(out / "traces" / f"{name}.txt", out / "screenshots" / f"{name}.png", n,
               f"$ python main.py  [{name}]")
        print("rendered", name)
