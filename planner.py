
import streamlit as st
from datetime import date
import database as db


def sort_tasks(tasks):
    priority_order = {
        "high": 1,
        "medium": 2,
        "low": 3
    }

    return sorted(
        tasks,
        key=lambda task: priority_order[task["priority"].lower()]
    )


def create_schedule(tasks, available_hours):
    tasks = sort_tasks(tasks)
    schedule = []

    for task in tasks:
        if available_hours <= 0:
            break

        study_hours = min(task["hours"], available_hours)

        schedule.append({
            "name": task["name"],
            "subject": task["subject"],
            "hours": study_hours
        })

        available_hours -= study_hours

    return schedule


def reschedule_task(task, new_date, available_hours):
    if available_hours < task["hours"]:
        return None

    return {
        "name": task["name"],
        "subject": task["subject"],
        "date": str(new_date),
        "hours": task["hours"]
    }


def filter_schedule_by_subject(schedule, selected_subject):
    if selected_subject == "All Subjects":
        return schedule

    return [
        task for task in schedule
        if task["subject"] == selected_subject
    ]


def show():
    st.header("📚 Study Planner")

    st.write(
        "Organize your study tasks and create your daily schedule."
    )

    if "generated_schedule" not in st.session_state:
        st.session_state.generated_schedule = []

    # Add New Task
    st.subheader("Add New Task")

    with st.form("planner_form"):
        name = st.text_input("Task Name")
        subject = st.text_input("Subject")

        priority = st.selectbox(
            "Priority",
            ["High", "Medium", "Low"]
        )

        hours = st.number_input(
            "Required Study Hours",
            min_value=0.5,
            step=0.5
        )

        submitted = st.form_submit_button("Add Task")

        if submitted:
            if name.strip() and subject.strip():

                success, message = db.add_planner_task(
                    name.strip(),
                    subject.strip(),
                    priority,
                    hours
                )

                if success:
                    st.success(message)
                    st.session_state.generated_schedule = []

                else:
                    st.error(message)

            else:
                st.error(
                    "Please enter task name and subject."
                )

    st.divider()
    st.subheader("Your Tasks")

    # Load tasks from SQLite
    planner_tasks = db.get_planner_tasks()

    if planner_tasks:

        st.dataframe(
            planner_tasks,
            use_container_width=True
        )

        available_hours = st.number_input(
            "Available Study Hours",
            min_value=0.5,
            value=2.0,
            step=0.5
        )

        # Generate Schedule
        if st.button("Generate Study Schedule"):

            st.session_state.generated_schedule = (
                create_schedule(
                    planner_tasks,
                    available_hours
                )
            )

        if st.session_state.generated_schedule:

            st.divider()
            st.subheader("Your Study Schedule")

            st.dataframe(
                st.session_state.generated_schedule,
                use_container_width=True
            )

            # Subject Filtering
            st.subheader("Filter Schedule by Subject")

            subjects = sorted(set(
                task["subject"]
                for task in st.session_state.generated_schedule
            ))

            selected_subject = st.selectbox(
                "Choose a Subject",
                ["All Subjects"] + subjects
            )

            filtered_schedule = filter_schedule_by_subject(
                st.session_state.generated_schedule,
                selected_subject
            )

            st.subheader("Filtered Study Schedule")

            st.dataframe(
                filtered_schedule,
                use_container_width=True
            )

        st.divider()

        # Reschedule a Missed Task
        st.subheader("🔄 Reschedule a Missed Task")

        selected_index = st.selectbox(
            "Select the missed task",
            range(len(planner_tasks)),
            format_func=lambda i: planner_tasks[i]["name"]
        )

        new_date = st.date_input(
            "Choose a New Study Date",
            min_value=date.today()
        )

        reschedule_hours = st.number_input(
            "Available Hours on New Date",
            min_value=0.5,
            value=2.0,
            step=0.5,
            key="reschedule_hours"
        )

        if st.button("Reschedule Task"):

            selected_task = planner_tasks[selected_index]

            new_session = reschedule_task(
                selected_task,
                new_date,
                reschedule_hours
            )

            if new_session:

                success, message = db.add_rescheduled_session(
                    selected_task["id"],
                    new_session["date"],
                    new_session["hours"]
                )

                if success:
                    st.success(
                        "Task rescheduled successfully!"
                    )

                else:
                    st.error(message)

            else:
                st.warning(
                    "Available hours are not enough for this task."
                )

    else:
        st.info("No tasks added yet.")

    # Load rescheduled sessions from SQLite
    rescheduled_sessions = db.get_rescheduled_sessions()

    if rescheduled_sessions:

        st.divider()
        st.subheader("Your Rescheduled Sessions")

        displayed_sessions = [
            {
                "name": session["name"],
                "subject": session["subject"],
                "date": session["date"],
                "hours": session["hours"]
            }
            for session in rescheduled_sessions
        ]

        st.dataframe(
            displayed_sessions,
            use_container_width=True
        )
