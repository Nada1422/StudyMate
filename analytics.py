import pandas as pd
from database import get_study_sessions, get_tasks

def get_total_hours(sessions_df):
    if sessions_df is None or len(sessions_df) == 0:
        return 0.0

    if not isinstance(sessions_df, pd.DataFrame):
        sessions_df = pd.DataFrame(sessions_df)

    if "hours" not in sessions_df.columns:
        return 0.0

    hours = pd.to_numeric(sessions_df["hours"], errors="coerce").fillna(0.0)
    return float(hours.sum())




def get_hours_by_subject(sessions_df):
    if sessions_df is None or len(sessions_df) == 0:
        return pd.DataFrame(columns=["subject", "hours"])

    if not isinstance(sessions_df, pd.DataFrame):
        sessions_df = pd.DataFrame(sessions_df)

    if "subject" not in sessions_df.columns or "hours" not in sessions_df.columns:
        return pd.DataFrame(columns=["subject", "hours"])

    df = sessions_df.copy()
    df["hours"] = pd.to_numeric(df["hours"], errors="coerce").fillna(0.0)
    grouped = df.groupby("subject", as_index=False)["hours"].sum()
    return grouped.sort_values(by="hours", ascending=False)




def get_completion_rate(tasks_df):
    if tasks_df is None or len(tasks_df) == 0:
        return 0.0

    if not isinstance(tasks_df, pd.DataFrame):
        tasks_df = pd.DataFrame(tasks_df)

    if "status" not in tasks_df.columns:
        return 0.0

    statuses = tasks_df["status"].astype(str).str.strip().str.lower()
    completed_count = statuses.isin(["completed", "done"]).sum()
    total_count = len(tasks_df)
    return round((completed_count / total_count) * 100, 1)




def get_study_trend(sessions_df):
    if sessions_df is None or len(sessions_df) == 0:
        return pd.DataFrame(columns=["date", "hours"])

    if not isinstance(sessions_df, pd.DataFrame):
        sessions_df = pd.DataFrame(sessions_df)

    if "date" not in sessions_df.columns or "hours" not in sessions_df.columns:
        return pd.DataFrame(columns=["date", "hours"])

    df = sessions_df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.date
    df = df.dropna(subset=["date"])
    df["hours"] = pd.to_numeric(df["hours"], errors="coerce").fillna(0.0)

    trend = df.groupby("date", as_index=False)["hours"].sum()
    return trend.sort_values(by="date", ascending=True)



def get_weekly_study_hours(sessions_df):
    if sessions_df is None or len(sessions_df) == 0:
        return pd.DataFrame(columns=["week_start", "hours"])

    if not isinstance(sessions_df, pd.DataFrame):
        sessions_df = pd.DataFrame(sessions_df)

    if "date" not in sessions_df.columns or "hours" not in sessions_df.columns:
        return pd.DataFrame(columns=["week_start", "hours"])

    df = sessions_df.copy()

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])

    df["hours"] = pd.to_numeric(
        df["hours"], errors="coerce"
    ).fillna(0.0)

    # Get the Monday of each week
    df["week_start"] = (
        df["date"].dt.to_period("W-SUN").dt.start_time
    )

    weekly_data = df.groupby(
        "week_start", as_index=False
    )["hours"].sum()

    weekly_data["week_start"] = weekly_data["week_start"].dt.date

    return weekly_data.sort_values("week_start")



def load_analytics_data():
    sessions = get_study_sessions()
    tasks = get_tasks()

    sessions_df = pd.DataFrame(sessions)

    tasks_df = pd.DataFrame(
        tasks,
        columns=[
            "id", "title", "description", "subject_id",
            "code", "subject", "deadline", "priority", "status"
        ]
    )

    return sessions_df, tasks_df


def get_study_consistency(sessions_df):
    if sessions_df is None or len(sessions_df) == 0:
        return {
            "study_days": 0,
            "missed_days": 0,
            "longest_streak": 0,
            "consistency_rate": 0.0
        }

    if not isinstance(sessions_df, pd.DataFrame):
        sessions_df = pd.DataFrame(sessions_df)

    if "date" not in sessions_df.columns:
        return {
            "study_days": 0,
            "missed_days": 0,
            "longest_streak": 0,
            "consistency_rate": 0.0
        }

    dates = pd.to_datetime(
        sessions_df["date"], errors="coerce"
    ).dropna().dt.normalize().drop_duplicates().sort_values()

    if dates.empty:
        return {
            "study_days": 0,
            "missed_days": 0,
            "longest_streak": 0,
            "consistency_rate": 0.0
        }

    study_days = len(dates)
    total_days = (dates.iloc[-1] - dates.iloc[0]).days + 1
    missed_days = total_days - study_days
    consistency_rate = (study_days / total_days) * 100

    longest_streak = 1
    current_streak = 1

    for i in range(1, len(dates)):
        difference = (dates.iloc[i] - dates.iloc[i - 1]).days

        if difference == 1:
            current_streak += 1
        else:
            current_streak = 1

        longest_streak = max(longest_streak, current_streak)

    return {
        "study_days": study_days,
        "missed_days": missed_days,
        "longest_streak": longest_streak,
        "consistency_rate": round(consistency_rate, 1)
    }


if __name__ == "__main__":
    sample_sessions = pd.DataFrame([
        {"subject": "Math", "hours": 2.0, "date": "2026-11-27"},
        {"subject": "CS", "hours": 3.5, "date": "2026-11-28"},
        {"subject": "Math", "hours": 1.5, "date": "2026-11-28"},
    ])
    print("Total hours:", get_total_hours(sample_sessions))
    print(get_hours_by_subject(sample_sessions))
    sample_tasks = pd.DataFrame([
        {"title": "Task 1", "status": "Completed"},
        {"title": "Task 2", "status": "Pending"},
    ])
    print("Completion rate (%):", get_completion_rate(sample_tasks))
    print(get_study_trend(sample_sessions))

    print("Study Consistency:")
    print(get_study_consistency(sample_sessions))

    print("Weekly Study Hours:")
    print(get_weekly_study_hours(sample_sessions))
