
# 📚 StudyMate

StudyMate is a smart study planner built with Python and Streamlit. It helps university students organize their study schedules, manage subjects and tasks, track deadlines, record study hours, and monitor their academic progress through interactive charts.

## 🌐 Live Application

**[Launch StudyMate](https://studymate-nu.streamlit.app/)**

The application is hosted on Streamlit Community Cloud.

## Live Deployment

StudyMate is deployed on Streamlit Community Cloud.

[Launch StudyMate](https://studymate-nu.streamlit.app/)

## Project Documentation

- [Software Requirements Specification](StudyMate_SRS.docx)
- [Technical Documentation](StudyMate_Technical_Documentation.pdf)
- [System Design and Modeling Diagrams](docs/)

## Testing

The project includes unit and integration tests.
All 95 tests passed during local testing.
Automated testing is configured using GitHub Actions.

## Features

| Feature | Description |
|---|---|
| Authentication | User registration, sign-in, and separate user data |
| Subject Management | Add, edit, and delete subjects |
| Task Management | Manage tasks, deadlines, priorities, and completion status |
| Dashboard | Task summaries, upcoming deadlines, weekly hours, and study streaks |
| Study Planner | Generate study schedules based on task priorities and available hours |
| Subject Filtering | Filter generated study schedules by subject |
| Task Rescheduling | Reschedule missed study tasks and save sessions |
| Deadline Notifications | Display reminders for approaching deadlines |
| Performance Analytics | Track study hours, progress, and weekly performance |
| CSV Export | Export study tasks into CSV files |
| Database | Store and retrieve application data using SQLite |

## Technologies Used

- Python 3.12
- Streamlit
- SQLite
- Pandas
- Plotly
- Pytest
- Git and GitHub
- GitHub Actions
- Streamlit Community Cloud

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/Nada1422/StudyMate.git
cd StudyMate
```

### 2. Install Dependencies

Python 3.12 is recommended.

```bash
python -m pip install -r requirements.txt
```

### 3. Run the Application

```bash
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

Create a new account using the Register tab, then sign in to access the application.

## Project Structure

| File | Purpose |
|---|---|
| `app.py` | Main application and page navigation |
| `auth.py`, `auth_ui.py` | Authentication and user account management |
| `subject_management.py` | Subject management |
| `task_management.py` | Task management |
| `planner.py` | Study scheduling and rescheduling |
| `dashboard.py`, `dashboard_page.py` | Student dashboard |
| `analytics.py`, `analytics_page.py` | Performance analytics |
| `charts.py` | Interactive charts |
| `progress_tracker.py` | Academic progress tracking |
| `notifications.py` | Deadline notifications |
| `database.py` | SQLite database operations |
| `tests/` | Automated tests |
| `docs/` | Project documentation and system modeling |

## System Architecture

StudyMate uses a modular architecture consisting of:

- Presentation layer: Streamlit user interface.
- Application layer: Python feature modules.
- Authentication layer: User registration and login.
- Data layer: SQLite databases with separate user data.

The application uses individual page functions to provide modular navigation and maintainability.

## Software Documentation

Project documentation is available in the [docs directory](docs/), including:

- Software Requirements Specification (SRS)
- Use Case Diagram
- Class Diagram
- Sequence Diagram
- Activity Diagram
- State Diagram
- System Architecture Diagram
- [Agile Tracking and Scrum Meeting Notes](docs/scrum-meeting-notes.md)

## Automated Testing

The project uses Pytest and Streamlit AppTest for unit and integration testing.

To run the automated test suite:

```bash
python -m pytest tests/ -v
```

During local verification, 95 automated tests passed successfully.

Testing covers authentication, database operations, subject management, task management, study planning, analytics, notifications, and CSV export.

## CI/CD and Deployment

GitHub Actions is used to execute automated tests and validate code changes.

The application is deployed on Streamlit Community Cloud from the main branch.

- [GitHub Actions](https://github.com/Nada1422/StudyMate/actions)
- [Live Application](https://studymate-nu.streamlit.app/)

## Agile Project Management

The project follows an Agile Scrum approach using:

- GitHub Issues
- GitHub Projects Board
- Project Backlog
- Project Milestones
- Dedicated Feature Branches
- Pull Requests
- Scrum Meeting Documentation

## Team Workflow

1. Create an issue for each feature or development task.
2. Develop features in dedicated branches.
3. Submit changes through pull requests.
4. Review the changes and verify automated tests.
5. Merge completed changes into the main branch.

## Team Members

| Member | Responsibilities |
|---|---|
| Nada Ahmed | Task Management, Subject Management, Authentication |
| Radwa Mohamed | Study Planner and Scheduling |
| Yasmin Ibrahim | Performance Analytics |
| Gehad Eid | Database, Notifications, CSV Export |
| Tallah Khaled | User Interface, Dashboard, Integration Testing |

## Repository

https://github.com/Nada1422/StudyMate
