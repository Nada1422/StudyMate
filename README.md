# 📚 StudyMate

A smart study planner built with Python and Streamlit. It helps students
organize their study schedules, manage subjects and deadlines, track their
study hours and monitor their academic progress with interactive charts.

## Features

| Area | Files |
|---|---|
| Registration and sign in (each account has its own private data) | `auth.py`, `auth_ui.py` |
| Subjects and tasks (add / edit / delete, due date, priority, status) | `subject_management.py`, `task_management.py` |
| Home dashboard (task summary, deadlines, weekly hours, study streak) | `dashboard.py`, `dashboard_page.py` |
| Study planner (schedule ordered by priority) | `planner.py` |
| Progress, study hours, weekly hours and consistency, Plotly charts | `progress_tracker.py`, `analytics.py`, `charts.py`, `analytics_page.py` |
| SQLite database and deadline notifications | `database.py`, `notifications.py` |
| Streamlit interface and page navigation | `app.py` |
| Tests | `tests/` |

## Getting started

1. Install Python 3.12 or newer.
2. Install the requirements:

   ```
   pip install -r requirements.txt
   ```

3. Run the app:

   ```
   streamlit run app.py
   ```

   It opens at http://localhost:8501. Create an account on the **Register**
   tab, then sign in.

## Running the tests

```
python -m pytest -q
```

The same command runs automatically on GitHub for every Pull Request
to `main`.

## How the interface is organized

`app.py` checks that the user is signed in, then shows the page chosen in the
sidebar. Each page is a `show()` function in its own file, listed in the
`PAGES` dictionary:

```python
PAGES = {
    "Home": dashboard_page.show,
    "Subject Management": subject_management.show,
    "Task Management": task_management.show,
    "Study Planner": planner.show,
    "Analytics": analytics_page.show,
}
```

To add a new page, write a `show()` function in your own file and add one
line to `PAGES`. You never need to edit the other pages.

## Team workflow

- Never commit directly to `main`.
- Every feature lives on its own branch named `feature/<name>`.
- When a feature is ready, open a Pull Request into `main`.
- At least one teammate reviews the Pull Request, and the tests must pass
  before merging.

## Team

| Member | Role |
|---|---|
| 1 | Task Management |
| 2 | Study Planner |
| 3 | Performance Analytics |
| 4 | Database and Notifications |
| 5 | UI, Integration and Testing |
