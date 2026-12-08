"""Productivity analysis with Pandas: metrics, summary tables, and written insights."""
import pandas as pd

from .config import CATEGORIES, PRIORITIES
from .exceptions import StorageError

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def load_dataframe(csv_path, today: str) -> pd.DataFrame:
    """Read the CSV and derive analysis columns."""
    try:
        df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    except (OSError, pd.errors.ParserError) as exc:
        raise StorageError(f"Could not read data for analysis: {exc}") from exc
    for col in ("created_date", "due_date", "completed_date"):
        df[col] = pd.to_datetime(df[col].replace("", pd.NA), format="%Y-%m-%d", errors="coerce")
    for col in ("estimated_minutes", "actual_minutes"):
        df[col] = pd.to_numeric(df[col].replace("", pd.NA), errors="coerce")
    now = pd.Timestamp(today)
    df["is_completed"] = df["status"] == "Completed"
    df["days_to_complete"] = (df["completed_date"] - df["created_date"]).dt.days
    df["on_time"] = (df["completed_date"] <= df["due_date"]).where(df["is_completed"] & df["due_date"].notna())
    df["is_overdue"] = (~df["is_completed"]) & df["due_date"].notna() & (df["due_date"] < now)
    return df


def _rate(num, den):
    return round(100 * num / den, 1) if den else 0.0


def summarize(df: pd.DataFrame) -> dict:
    """Return headline metrics and tables used by the report and charts."""
    total = len(df)
    done = int(df["is_completed"].sum())
    on_time_known = df["on_time"].dropna()
    ratio = (df["actual_minutes"] / df["estimated_minutes"]).dropna()
    completion_rate = _rate(done, total)
    on_time_rate = _rate(int(on_time_known.sum()), len(on_time_known))
    overdue = int(df["is_overdue"].sum())
    open_tasks = total - done
    score = round(0.5 * completion_rate + 0.3 * on_time_rate
                  + 0.2 * (100 - _rate(overdue, total)), 1) if total else 0.0

    by_cat = (df.groupby("category")
                .agg(total=("id", "count"), completed=("is_completed", "sum"),
                     avg_actual_min=("actual_minutes", "mean"),
                     avg_days=("days_to_complete", "mean"))
                .reindex([c for c in CATEGORIES if c in set(df["category"])]))
    by_cat["completion_rate"] = (100 * by_cat["completed"] / by_cat["total"]).round(1)
    by_cat = by_cat.round(1)

    by_pri = (df.groupby("priority")
                .agg(total=("id", "count"), completed=("is_completed", "sum"),
                     avg_days=("days_to_complete", "mean"))
                .reindex([p for p in PRIORITIES if p in set(df["priority"])]))
    by_pri["completion_rate"] = (100 * by_pri["completed"] / by_pri["total"]).round(1)
    by_pri = by_pri.round(1)

    # weekly trend: tasks created vs completed per week (week starts Monday)
    created_w = df["created_date"].dt.to_period("W").dt.start_time.value_counts()
    done_w = df.loc[df["is_completed"], "completed_date"].dt.to_period("W").dt.start_time.value_counts()
    weekly = pd.DataFrame({"created": created_w, "completed": done_w}).fillna(0).astype(int).sort_index()
    weekly.index.name = "week_start"

    weekday = (df.loc[df["is_completed"], "completed_date"].dt.day_name()
                 .value_counts().reindex(WEEKDAYS, fill_value=0))

    return {
        "total": total, "completed": done, "in_progress": int((df["status"] == "In Progress").sum()),
        "pending": int((df["status"] == "Pending").sum()), "open": open_tasks,
        "completion_rate": completion_rate, "on_time_rate": on_time_rate, "overdue": overdue,
        "avg_days_to_complete": round(df["days_to_complete"].mean(), 2),
        "total_minutes": int(df["actual_minutes"].sum()),
        "avg_estimation_ratio": round(ratio.mean(), 2) if len(ratio) else None,
        "productivity_score": score,
        "by_category": by_cat, "by_priority": by_pri, "weekly": weekly, "weekday": weekday,
    }


def generate_insights(s: dict) -> list:
    """Turn the metrics into plain-English insights."""
    out = []
    cat = s["by_category"].dropna(subset=["completion_rate"])
    if len(cat):
        best, worst = cat["completion_rate"].idxmax(), cat["completion_rate"].idxmin()
        out.append(f"Best category: {best} ({cat.loc[best, 'completion_rate']}% completed); "
                   f"weakest: {worst} ({cat.loc[worst, 'completion_rate']}%).")
    if s["weekday"].sum():
        top = s["weekday"].idxmax()
        weekend = int(s["weekday"][["Saturday", "Sunday"]].sum())
        out.append(f"Most productive weekday: {top} ({int(s['weekday'][top])} completions); "
                   f"only {weekend} completions happened on weekends.")
    pri = s["by_priority"]
    if "High" in pri.index and "Low" in pri.index:
        out.append(f"High-priority tasks finish in {pri.loc['High', 'avg_days']} days on average "
                   f"versus {pri.loc['Low', 'avg_days']} days for Low priority.")
    ratio = s["avg_estimation_ratio"]
    if ratio:
        verdict = "under-estimate" if ratio > 1.05 else "over-estimate" if ratio < 0.95 else "estimate accurately"
        out.append(f"Actual time is {ratio}x the estimate on average: you tend to {verdict} effort.")
    out.append(f"{s['on_time_rate']}% of completed tasks met their due date; "
               f"{s['overdue']} open task(s) are currently overdue.")
    wk = s["weekly"]
    if len(wk) >= 4:
        first, last = wk["completed"].iloc[:len(wk)//2].mean(), wk["completed"].iloc[len(wk)//2:].mean()
        trend = "rising" if last > first * 1.1 else "falling" if last < first * 0.9 else "steady"
        out.append(f"Weekly completions are {trend} ({first:.1f}/week in the first half vs {last:.1f}/week in the second).")
    return out


def format_report(s: dict) -> str:
    lines = ["=" * 60, "PRODUCTIVITY SUMMARY", "=" * 60,
             f"Total tasks            : {s['total']}",
             f"Completed              : {s['completed']} ({s['completion_rate']}%)",
             f"In progress / Pending  : {s['in_progress']} / {s['pending']}",
             f"Overdue open tasks     : {s['overdue']}",
             f"On-time completion rate: {s['on_time_rate']}%",
             f"Avg days to complete   : {s['avg_days_to_complete']}",
             f"Total time logged      : {s['total_minutes']} min ({s['total_minutes']/60:.1f} h)",
             f"Productivity score     : {s['productivity_score']} / 100",
             "", "By category:", s["by_category"].to_string(),
             "", "By priority:", s["by_priority"].to_string(),
             "", "Completions by weekday:", s["weekday"].to_string(),
             "", "INSIGHTS"]
    lines += [f"  {i}. {t}" for i, t in enumerate(generate_insights(s), 1)]
    return "\n".join(lines)
