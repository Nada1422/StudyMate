import streamlit as st

from auth import AUTH_SESSION_KEY, init_auth_db
from auth_ui import show_auth, show_account_sidebar
from database import init_db, user_database
from task_export_page import show

st.set_page_config(
    page_title="StudyMate - Export Tasks",
    page_icon="📚",
    layout="wide"
)

init_auth_db()

user = st.session_state.get(AUTH_SESSION_KEY)

if not user:
    show_auth()
    st.stop()

show_account_sidebar(user)

with user_database(user["id"]):
    init_db()
    show()
