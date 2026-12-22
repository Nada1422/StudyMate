"""Analytics page: logs study sessions and shows metrics and charts.

The calculations live in analytics.py and the Plotly figures in charts.py.
This file only builds the Streamlit screen around them.
"""
from datetime import date

import streamlit as st

from database import get_subjects, add_study_session
from analytics import (
    load_analytics_data,
    get_total_hours,
    get_hours_by_subject,
    get_completion_rate,
    get_study_trend,
    get_weekly_study_hours,
    get_study_consistency,
)
from charts import (
    plot_hours_by_subject,
    plot_study_trend,
    plot_task_status,
    plot_weekly_study_hours,
    plot_study_consistency,
)


def _log_session_form():
    st.subheader("➕ Log a study session for a subject")

    subjects = get_subjects()
    if not subjects:
        st.info("Add a subject first (Subject Management page).")
        return

    with st.form("log_session_form", clear_on_submit=True):
        subject = st.selectbox(
            "Subject",
            subjects,
            format_func=lambda s: f"{s[1]} - {s[2]}",
        )
        hours = st.number_input(
            "Hours studied", min_value=0.5, max_value=24.0,
            value=1.0, step=0.5,
        )
        study_date = st.date_input("Date", value=date.today())
        submitted = st.form_submit_button("Save session")

    if submitted:
        success, message = add_study_session(
            subject[0], hours, study_date.isoformat()
        )
        if success:
            st.success(message)
        else:
            st.warning(message)


def _show_metrics(sessions_df, tasks_df):
    col1, col2 = st.columns(2)
    col1.metric("Total Study Hours", f"{get_total_hours(sessions_df):.1f}")
    col2.metric(
        "Task Completion Rate", f"{get_completion_rate(tasks_df):.1f}%"
    )

    st.divider()
    st.subheader("Study Consistency")

    consistency = get_study_consistency(sessions_df)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Study Days", consistency["study_days"])
    col2.metric("Missed Days", consistency["missed_days"])
    col3.metric("Longest Streak", consistency["longest_streak"])
    col4.metric("Consistency Rate", f"{consistency['consistency_rate']}%")

    return consistency


def _show_charts(sessions_df, tasks_df, consistency):
    figures = [
        plot_hours_by_subject(get_hours_by_subject(sessions_df)),
        plot_study_trend(get_study_trend(sessions_df)),
        plot_weekly_study_hours(get_weekly_study_hours(sessions_df)),
        plot_study_consistency(consistency),
        plot_task_status(tasks_df),
    ]
    # Hide charts that have no data (the chart helpers return None).
    figures = [fig for fig in figures if fig is not None]

    if not figures or sessions_df is None or len(sessions_df) == 0:
        st.info("No study sessions yet. Log a session to see your charts.")

    left, right = st.columns(2)
    for index, fig in enumerate(figures):
        (left if index % 2 == 0 else right).plotly_chart(
            fig, width="stretch"
        )


def show():
    st.header("📊 Analytics")

    _log_session_form()
    st.divider()

    sessions_df, tasks_df = load_analytics_data()
    consistency = _show_metrics(sessions_df, tasks_df)
    _show_charts(sessions_df, tasks_df, consistency)
