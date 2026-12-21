"""Streamlit registration, sign-in and sign-out controls."""
import streamlit as st
from auth import AUTH_SESSION_KEY, authenticate_user, register_user


def show_auth():
    st.title("📚 StudyMate")
    st.subheader("Your personal study planner")
    st.caption("Sign in to access your private study workspace.")
    login_tab, register_tab = st.tabs(["Sign In", "Register"])
    with login_tab:
        with st.form("signin_form", clear_on_submit=True):
            email = st.text_input("Email", key="signin_email", max_chars=254)
            password = st.text_input("Password", type="password", key="signin_password", max_chars=128)
            submitted = st.form_submit_button("Sign In")
        if submitted:
            user = authenticate_user(email, password)
            if user is None:
                st.error("Sign-in failed. Check your credentials or try again later.")
            else:
                st.session_state[AUTH_SESSION_KEY] = user
                st.rerun()
    with register_tab:
        with st.form("registration_form", clear_on_submit=True):
            name = st.text_input("Full Name", key="register_name", max_chars=100)
            email = st.text_input("Email", key="register_email", max_chars=254)
            password = st.text_input("Password", type="password", key="register_password", max_chars=128,
                                     help="At least 15 characters; a passphrase is welcome.")
            confirm = st.text_input("Confirm Password", type="password", key="register_confirm", max_chars=128)
            submitted = st.form_submit_button("Create Account")
        if submitted:
            success, message = register_user(name, email, password, confirm)
            if success:
                st.success(message)
            else:
                st.error(message)


def show_account_sidebar(user):
    st.sidebar.write(f"Signed in as {user['name']}")
    if st.sidebar.button("Sign Out", key="signout"):
        # Also remove planner tasks and any user-specific widget state.
        st.session_state.clear()
        st.rerun()
