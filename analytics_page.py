"""Analytics page: logs study sessions and shows the charts.

The calculations live in analytics.py and the Plotly figures in charts.py
(Member 3). This file only builds the Streamlit screen around them.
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
)
from charts import (
    plot_hours_by_subject,
    plot_study_trend,
    plot_task_status,
)


def _log_session_form():
    st.subheader("➕ Log a study session")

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


def show():
    st.header("📊 Analytics")

    _log_session_form()
    st.divider()

    sessions_df, tasks_df = load_analytics_data()

    col1, col2 = st.columns(2)
    col1.metric("Total Study Hours", f"{get_total_hours(sessions_df):.1f}")
    col2.metric(
        "Task Completion Rate", f"{get_completion_rate(tasks_df):.1f}%"
    )

    charts = [
        plot_hours_by_subject(get_hours_by_subject(sessions_df)),
        plot_study_trend(get_study_trend(sessions_df)),
        plot_task_status(tasks_df),
    ]
    shown = False
    for fig in charts:
        if fig is not None:
            st.plotly_chart(fig, width="stretch")
            shown = True

    if not shown:
        st.info("No data yet. Log a study session or add tasks to see charts.")
