"""Dashboard calculations (no Streamlit code here, so they are easy to test).

Task rows are the tuples returned by database.get_tasks():
(id, title, description, subject_id, code, subject, deadline, priority, status)
"""
from datetime import date, datetime, time, timedelta

import pandas as pd

TITLE, CODE, DEADLINE, PRIORITY, STATUS = 1, 4, 6, 7, 8

# Dashboard settings: defined once so labels, alerts and calculations never disagree.
DUE_SOON_DAYS = 3   # a task due within this many days counts as "due soon"
RECENT_DAYS = 7     # length of the recent study-hours chart


def parse_deadline(value):
    """Return a datetime for an ISO deadline, or None if it is invalid."""
    if isinstance(value, datetime):
        return value
    if isinstance(value, date):
        return datetime.combine(value, time(23, 59))

    text = str(value).strip()
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        try:
            return datetime.combine(date.fromisoformat(text[:10]), time(23, 59))
        except ValueError:
            return None


def summarize_tasks(tasks, now=None, days_ahead=DUE_SOON_DAYS):
    """Count tasks by state and compute the completion percentage."""
    now = now or datetime.now()
    summary = {
        "total": len(tasks),
        "completed": 0,
        "pending": 0,
        "in_progress": 0,
        "overdue": 0,
        "due_soon": 0,
        "progress": 0.0,
    }

    for task in tasks:
        status = task[STATUS]
        if status == "Completed":
            summary["completed"] += 1
            continue

        summary["in_progress" if status == "In Progress" else "pending"] += 1

        due = parse_deadline(task[DEADLINE])
        if due is None:
            continue
        if due < now:
            summary["overdue"] += 1
        elif (due.date() - now.date()).days <= days_ahead:
            summary["due_soon"] += 1

    if summary["total"]:
        summary["progress"] = summary["completed"] / summary["total"] * 100
    return summary


def get_upcoming_tasks(tasks, limit=5, now=None):
    """The next unfinished tasks, earliest deadline first."""
    now = now or datetime.now()
    upcoming = []

    for task in tasks:
        if task[STATUS] == "Completed":
            continue
        due = parse_deadline(task[DEADLINE])
        if due is None:
            continue
        upcoming.append({
            "Task": task[TITLE],
            "Subject": task[CODE],
            "Deadline": due.strftime("%b %d, %H:%M"),
            "Priority": task[PRIORITY],
            "Days Left": (due.date() - now.date()).days,
            "_due": due,
        })

    upcoming.sort(key=lambda item: item["_due"])
    for item in upcoming:
        del item["_due"]
    return upcoming[:limit]


def _session_dates(sessions_df):
    if sessions_df is None or len(sessions_df) == 0:
        return pd.DataFrame(columns=["date", "hours"])
    if "date" not in sessions_df.columns or "hours" not in sessions_df.columns:
        return pd.DataFrame(columns=["date", "hours"])

    df = sessions_df[["date", "hours"]].copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.date
    df["hours"] = pd.to_numeric(df["hours"], errors="coerce").fillna(0.0)
    return df.dropna(subset=["date"])


def get_hours_this_week(sessions_df, today=None):
    """Study hours since Monday of the current week."""
    today = today or date.today()
    monday = today - timedelta(days=today.weekday())
    df = _session_dates(sessions_df)
    return float(df[df["date"] >= monday]["hours"].sum())


def get_current_streak(sessions_df, today=None):
    """Consecutive study days up to today (or up to yesterday)."""
    today = today or date.today()
    days = set(_session_dates(sessions_df)["date"])

    day = today if today in days else today - timedelta(days=1)
    streak = 0
    while day in days:
        streak += 1
        day -= timedelta(days=1)
    return streak


def get_recent_daily_hours(sessions_df, days=RECENT_DAYS, today=None):
    """Total hours per day for the last N days (days with no study = 0)."""
    today = today or date.today()
    start = today - timedelta(days=days - 1)
    df = _session_dates(sessions_df)
    totals = df.groupby("date")["hours"].sum() if len(df) else {}

    return pd.DataFrame([
        {"date": start + timedelta(days=i),
         "hours": float(totals.get(start + timedelta(days=i), 0.0))}
        for i in range(days)
    ])
