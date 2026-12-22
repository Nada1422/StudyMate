"""Dashboard (Home) page: a summary of tasks, deadlines and study time."""
import streamlit as st

from auth import AUTH_SESSION_KEY
from database import get_tasks
from analytics import load_analytics_data
from charts import plot_study_trend
from notifications import get_notifications
from dashboard import (
    DUE_SOON_DAYS,
    RECENT_DAYS,
    summarize_tasks,
    get_upcoming_tasks,
    get_hours_this_week,
    get_current_streak,
    get_recent_daily_hours,
)


def _show_alerts():
    st.subheader("🔔 Deadline Alerts")

    alerts = get_notifications(days_ahead=DUE_SOON_DAYS)
    if not alerts:
        st.info(f"No overdue or upcoming deadlines in the next {DUE_SOON_DAYS} days.")
        return

    for alert in alerts:
        label = (
            f"**[{alert['subject']}]** {alert['message']} "
            f"*(Deadline: {alert['deadline']})*"
        )
        if alert["type"] == "Overdue":
            st.error(label)
        else:
            st.warning(label)


def show():
    user = st.session_state.get(AUTH_SESSION_KEY) or {}
    name = user.get("name")
    st.header(f"👋 Welcome back, {name}!" if name else "👋 Welcome back!")
    st.write("Organize your subjects and track your progress.")

    tasks = get_tasks()
    sessions_df, _ = load_analytics_data()
    stats = summarize_tasks(tasks)

    cols = st.columns(5)
    cols[0].metric("Overall Completion Progress", f"{stats['progress']:.1f}%")
    cols[1].metric("Overdue Tasks", stats["overdue"])
    cols[2].metric(f"Due in {DUE_SOON_DAYS} Days", stats["due_soon"])
    cols[3].metric("Hours This Week", f"{get_hours_this_week(sessions_df):.1f}")
    cols[4].metric(
        "Study Streak (days)", get_current_streak(sessions_df)
    )
    st.progress(min(max(stats["progress"] / 100.0, 0.0), 1.0))

    if stats["total"] == 0:
        st.info(
            "Welcome! Start by adding a subject (Subject Management), "
            "then your first task (Task Management)."
        )

    st.divider()
    left, right = st.columns([3, 2])

    with left:
        st.subheader("📅 Next Deadlines")
        upcoming = get_upcoming_tasks(tasks, limit=5)
        if upcoming:
            st.dataframe(upcoming, hide_index=True, width="stretch")
        else:
            st.info("No unfinished tasks. Nice work!")

    with right:
        _show_alerts()

    st.divider()
    st.subheader(f"📈 Last {RECENT_DAYS} Days")
    recent = get_recent_daily_hours(sessions_df, days=RECENT_DAYS)
    if recent["hours"].sum() > 0:
        st.plotly_chart(plot_study_trend(recent), width="stretch")
    else:
        st.info(
            f"No study sessions in the last {RECENT_DAYS} days. "
            "Log one on the Analytics page."
        )
