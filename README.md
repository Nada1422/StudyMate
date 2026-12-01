# 📚 StudyMate

A smart study planner built with Python and Streamlit. It helps students
organize their study schedules, manage subjects and deadlines, track study
hours and monitor their academic progress.

## Features

| Area | Files |
|---|---|
| Subjects and tasks (add / edit / delete, due date, priority, status) | `subject_management.py`, `task_management.py` |
| Study planner (schedule ordered by priority) | `planner.py` |
| Progress and analytics | `progress_tracker.py` |
| SQLite database and deadline notifications | `database.py`, `notifications.py` |
| Streamlit interface | `app.py` |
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

   It opens at http://localhost:8501.

## Running the tests

```
python -m unittest discover -s tests -v
```

The same command runs automatically on GitHub for every Pull Request
to `main`.

## Team workflow

- Never commit directly to `main`.
- Every feature lives on its own branch named `feature/<name>`.
- When a feature is ready, open a Pull Request into `main`.
- At least one teammate reviews the Pull Request, and the tests must pass
  before merging.

## Adding a new page to the app

Write a `show()` function in your own file, then add one line to the `PAGES`
dictionary in `app.py`:

```python
PAGES = {
    ...
    "My Page": my_module.show,
}
```

## Team

| Member | Role |
|---|---|
| 1 | Task Management |
| 2 | Study Planner |
| 3 | Performance Analytics |
| 4 | Database and Notifications |
| 5 | UI, Integration and Testing |
