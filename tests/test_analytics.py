import pandas as pd

from analytics import (
    get_total_hours,
    get_hours_by_subject,
    get_completion_rate,
    get_study_trend,
    get_weekly_study_hours,
    get_study_consistency
)




def test_get_total_hours():
    sessions = pd.DataFrame([
        {"hours": 2},
        {"hours": 3},
        {"hours": 1}
    ])

    assert get_total_hours(sessions) == 6.0


def test_get_hours_by_subject():
    sessions = pd.DataFrame([
        {"subject": "Math", "hours": 2},
        {"subject": "Python", "hours": 3},
        {"subject": "Math", "hours": 1}
    ])

    result = get_hours_by_subject(sessions)

    assert result.iloc[0]["subject"] == "Math"
    assert result.iloc[0]["hours"] == 3


def test_get_completion_rate():
    tasks = pd.DataFrame([
        {"status": "Completed"},
        {"status": "Pending"},
        {"status": "Completed"},
        {"status": "In Progress"}
    ])

    assert get_completion_rate(tasks) == 50.0


def test_get_study_trend():
    sessions = pd.DataFrame([
        {"date": "2026-12-19", "hours": 2},
        {"date": "2026-12-19", "hours": 1},
        {"date": "2026-12-20", "hours": 3}
    ])

    result = get_study_trend(sessions)

    assert len(result) == 2
    assert result.iloc[0]["hours"] == 3
    assert result.iloc[1]["hours"] == 3




def test_weekly_study_hours():
    sessions = pd.DataFrame([
        {"date": "2026-11-23", "hours": 2},
        {"date": "2026-11-24", "hours": 3},
        {"date": "2026-11-30", "hours": 1.5}
    ])

    result = get_weekly_study_hours(sessions)

    assert len(result) == 2
    assert result.iloc[0]["hours"] == 5
    assert result.iloc[1]["hours"] == 1.5


def test_weekly_study_hours_empty():
    result = get_weekly_study_hours(pd.DataFrame())

    assert result.empty
    assert list(result.columns) == ["week_start", "hours"]




def test_study_consistency():
    sessions = pd.DataFrame([
        {"date": "2026-12-19"},
        {"date": "2026-12-19"},
        {"date": "2026-12-20"},
        {"date": "2026-12-22"}
    ])

    result = get_study_consistency(sessions)

    assert result["study_days"] == 3
    assert result["missed_days"] == 1
    assert result["longest_streak"] == 2
    assert result["consistency_rate"] == 75.0


def test_study_consistency_empty():
    result = get_study_consistency(pd.DataFrame())

    assert result == {
        "study_days": 0,
        "missed_days": 0,
        "longest_streak": 0,
        "consistency_rate": 0.0
    }


def test_study_consistency_invalid_dates():
    sessions = pd.DataFrame([
        {"date": "not-a-date"}
    ])

    result = get_study_consistency(sessions)

    assert result == {
        "study_days": 0,
        "missed_days": 0,
        "longest_streak": 0,
        "consistency_rate": 0.0
    }