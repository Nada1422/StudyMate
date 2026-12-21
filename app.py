import streamlit as st

from database import init_db, get_tasks, user_database
from auth import AUTH_SESSION_KEY, init_auth_db
from auth_ui import show_auth, show_account_sidebar
from notifications import get_notifications
from progress_tracker import calculate_progress
import subject_management
import task_management
import planner


from analytics import (
    load_analytics_data,
    get_total_hours,
    get_hours_by_subject,
    get_completion_rate,
    get_study_trend
)

from charts import (
    plot_hours_by_subject,
    plot_study_trend,
    plot_task_status
)


st.set_page_config(
    page_title="StudyMate",
    page_icon="📚",
    layout="wide"
)

init_auth_db()
user = st.session_state.get(AUTH_SESSION_KEY)
if not user:
    show_auth()
    st.stop()

show_account_sidebar(user)

# All existing features run against this account's database, never the shared legacy file.
with user_database(user["id"]):
    init_db()
    st.title("📚 StudyMate")
    st.subheader("Your personal study planner")

    page = st.sidebar.selectbox(
        "Navigation",
        [
            "Home",
            "Subject Management",
            "Task Management"  ,
            "Study Planner"
        ]
    )

    if page == "Home":
        st.write("Organize your subjects and track your progress.")

        tasks = get_tasks()
        task_dicts = [{"status": row[8]} for row in tasks]
        progress = calculate_progress(task_dicts)

        st.metric("Overall Completion Progress", f"{progress:.1f}%")
        st.progress(min(max(progress / 100.0, 0.0), 1.0))

        st.divider()
        st.subheader("Performance Analytics")

        sessions_df, tasks_df = load_analytics_data()

        total_hours = get_total_hours(sessions_df)
        completion_rate = get_completion_rate(tasks_df)

        col1, col2 = st.columns(2)

        col1.metric("Total Study Hours", f"{total_hours:.1f}")
        col2.metric("Task Completion Rate", f"{completion_rate:.1f}%")

        hours_df = get_hours_by_subject(sessions_df)
        trend_df = get_study_trend(sessions_df)

        hours_chart = plot_hours_by_subject(hours_df)
        if hours_chart is not None:
            st.plotly_chart(hours_chart, use_container_width=True)

        trend_chart = plot_study_trend(trend_df)
        if trend_chart is not None:
            st.plotly_chart(trend_chart, use_container_width=True)

        status_chart = plot_task_status(tasks_df)
        if status_chart is not None:
            st.plotly_chart(status_chart, use_container_width=True)

        st.divider()
        st.subheader("🔔 Deadline Alerts")

        alerts = get_notifications(days_ahead=3)
        if not alerts:
            st.info("No overdue or upcoming deadlines in the next 3 days.")
        else:
            for alert in alerts:
                label = f"**[{alert['subject']}]** {alert['message']} *(Deadline: {alert['deadline']})*"
                if alert["type"] == "Overdue":
                    st.error(label)
                else:
                    st.warning(label)

    elif page == "Subject Management":
        subject_management.show()

    elif page == "Task Management":
        task_management.show() 
    
    elif page == "Study Planner":
        planner.show()
