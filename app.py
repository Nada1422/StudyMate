import streamlit as st

from database import init_db, get_tasks, user_database
from auth import AUTH_SESSION_KEY, init_auth_db
from auth_ui import show_auth, show_account_sidebar
from notifications import get_notifications
from progress_tracker import calculate_progress
import subject_management
import task_management
import planner
import analytics_page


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


def show_home():
    st.write("Organize your subjects and track your progress.")

    tasks = get_tasks()
    task_dicts = [{"status": row[8]} for row in tasks]
    progress = calculate_progress(task_dicts)

    st.metric("Overall Completion Progress", f"{progress:.1f}%")
    st.progress(min(max(progress / 100.0, 0.0), 1.0))

    st.divider()
    st.subheader("🔔 Deadline Alerts")

    alerts = get_notifications(days_ahead=3)
    if not alerts:
        st.info("No overdue or upcoming deadlines in the next 3 days.")
    else:
        for alert in alerts:
            label = (
                f"**[{alert['subject']}]** {alert['message']} "
                f"*(Deadline: {alert['deadline']})*"
            )
            if alert["type"] == "Overdue":
                st.error(label)
            else:
                st.warning(label)


# To add a new page: write a show() function and add one line here.
PAGES = {
    "Home": show_home,
    "Subject Management": subject_management.show,
    "Task Management": task_management.show,
    "Study Planner": planner.show,
    "Analytics": analytics_page.show,
}

# Optional page: it appears automatically once the task-export feature
# (task_export_page.py) is merged into main.
try:
    import task_export_page
except ImportError:
    pass
else:
    PAGES["Export Tasks"] = task_export_page.show


# All features run against the signed-in account's own database.
with user_database(user["id"]):
    init_db()
    st.title("📚 StudyMate")
    st.subheader("Your personal study planner")

    page = st.sidebar.selectbox("Navigation", list(PAGES.keys()))
    PAGES[page]()
