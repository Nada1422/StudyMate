import pandas as pd

from charts import (
    plot_hours_by_subject,
    plot_study_trend,
    plot_task_status,
    plot_weekly_study_hours,
    plot_study_consistency
)


def test_plot_hours_by_subject():
    data = pd.DataFrame([
        {"subject": "Math", "hours": 3},
        {"subject": "Python", "hours": 2}
    ])

    result = plot_hours_by_subject(data)

    assert result is not None


def test_plot_study_trend():
    data = pd.DataFrame([
        {"date": "2026-12-19", "hours": 2},
        {"date": "2026-12-20", "hours": 3}
    ])

    result = plot_study_trend(data)

    assert result is not None


def test_plot_task_status():
    data = pd.DataFrame([
        {"status": "Completed"},
        {"status": "Pending"},
        {"status": "In Progress"}
    ])

    result = plot_task_status(data)

    assert result is not None


def test_plot_weekly_study_hours():
    data = pd.DataFrame([
        {"week_start": "2026-12-14", "hours": 5},
        {"week_start": "2026-12-21", "hours": 7}
    ])

    result = plot_weekly_study_hours(data)

    assert result is not None


def test_plot_study_consistency():
    data = {
        "study_days": 5,
        "missed_days": 2,
        "longest_streak": 3,
        "consistency_rate": 71.4
    }

    result = plot_study_consistency(data)

    assert result is not None


# EMPTY DATA TESTS

def test_plot_hours_by_subject_empty():
    assert plot_hours_by_subject(pd.DataFrame()) is None


def test_plot_study_trend_empty():
    assert plot_study_trend(pd.DataFrame()) is None


def test_plot_task_status_empty():
    assert plot_task_status(pd.DataFrame()) is None


def test_plot_weekly_study_hours_empty():
    assert plot_weekly_study_hours(pd.DataFrame()) is None


def test_plot_study_consistency_empty():
    assert plot_study_consistency({}) is None