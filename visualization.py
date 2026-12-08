"""Matplotlib charts (saved as PNG; headless-safe)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PALETTE = {"Completed": "#2e7d32", "In Progress": "#f9a825", "Pending": "#c62828"}


def _finish(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return path


def plot_weekly_trend(s, out):
    wk = s["weekly"]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    labels = [d.strftime("%d %b") for d in wk.index]
    ax.plot(labels, wk["created"], marker="o", color="#1565c0", label="Tasks created")
    ax.plot(labels, wk["completed"], marker="s", color="#2e7d32", label="Tasks completed")
    ax.fill_between(labels, wk["completed"], alpha=0.15, color="#2e7d32")
    ax.set_title("Weekly Task Creation vs Completion Trend")
    ax.set_xlabel("Week starting")
    ax.set_ylabel("Number of tasks")
    ax.legend(); ax.grid(alpha=0.3)
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    return _finish(fig, out / "01_weekly_trend.png")


def plot_category_status(df, out):
    table = df.pivot_table(index="category", columns="status", values="id", aggfunc="count", fill_value=0)
    table = table.reindex(columns=[c for c in PALETTE if c in table.columns])
    fig, ax = plt.subplots(figsize=(8, 4.8))
    table.plot(kind="bar", stacked=True, ax=ax, color=[PALETTE[c] for c in table.columns])
    ax.set_title("Task Status by Category")
    ax.set_xlabel("Category"); ax.set_ylabel("Number of tasks")
    ax.legend(title="Status"); ax.grid(axis="y", alpha=0.3)
    plt.setp(ax.get_xticklabels(), rotation=0)
    return _finish(fig, out / "02_category_status.png")


def plot_completion_by_priority(s, out):
    pri = s["by_priority"]
    fig, ax = plt.subplots(figsize=(6.5, 4.6))
    bars = ax.bar(pri.index, pri["completion_rate"], color=["#c62828", "#f9a825", "#2e7d32"][:len(pri)])
    for bar, val in zip(bars, pri["completion_rate"]):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 1, f"{val}%", ha="center")
    ax.set_ylim(0, 110)
    ax.set_title("Completion Rate by Priority")
    ax.set_xlabel("Priority"); ax.set_ylabel("Completion rate (%)")
    ax.grid(axis="y", alpha=0.3)
    return _finish(fig, out / "03_priority_completion.png")


def plot_weekday(s, out):
    wd = s["weekday"]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    colors = ["#1565c0"] * 5 + ["#90a4ae"] * 2
    ax.bar([d[:3] for d in wd.index], wd.values, color=colors)
    ax.set_title("Tasks Completed by Day of Week")
    ax.set_xlabel("Day"); ax.set_ylabel("Tasks completed")
    ax.grid(axis="y", alpha=0.3)
    return _finish(fig, out / "04_weekday_productivity.png")


def plot_estimate_vs_actual(df, out):
    d = df.dropna(subset=["estimated_minutes", "actual_minutes"])
    fig, ax = plt.subplots(figsize=(6.5, 5.2))
    ax.scatter(d["estimated_minutes"], d["actual_minutes"], alpha=0.65, color="#6a1b9a")
    top = max(d["estimated_minutes"].max(), d["actual_minutes"].max()) * 1.05
    ax.plot([0, top], [0, top], "--", color="grey", label="Perfect estimate")
    ax.set_title("Estimated vs Actual Time per Task")
    ax.set_xlabel("Estimated minutes"); ax.set_ylabel("Actual minutes")
    ax.legend(); ax.grid(alpha=0.3)
    return _finish(fig, out / "05_estimate_vs_actual.png")


def create_all_charts(df, summary, out_dir) -> list:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    return [plot_weekly_trend(summary, out), plot_category_status(df, out),
            plot_completion_by_priority(summary, out), plot_weekday(summary, out),
            plot_estimate_vs_actual(df, out)]
