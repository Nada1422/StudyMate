import streamlit as st

from database import init_db, user_database
from auth import AUTH_SESSION_KEY, init_auth_db
from auth_ui import show_auth, show_account_sidebar
import subject_management
import task_management
import planner
import analytics_page
import dashboard_page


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


# To add a new page: write a show() function and add one line here.
PAGES = {
    "Home": dashboard_page.show,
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
