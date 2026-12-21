import streamlit as st


def sort_tasks(tasks):
    priority_order = {
        "high": 1,
        "medium": 2,
        "low": 3
    }

    tasks.sort(
        key=lambda task: priority_order[task["priority"].lower()]
    )

    return tasks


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


def show():
    st.header("📚 Study Planner")

    st.write("Organize your study tasks and create your daily schedule.")

    if "planner_tasks" not in st.session_state:
        st.session_state.planner_tasks = []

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
                st.session_state.planner_tasks.append({
                    "name": name.strip(),
                    "subject": subject.strip(),
                    "priority": priority,
                    "hours": hours
                })

                st.success("Task added successfully!")
            else:
                st.error("Please enter task name and subject.")

    st.divider()

    st.subheader("Your Tasks")

    if st.session_state.planner_tasks:

        st.dataframe(
            st.session_state.planner_tasks,
            use_container_width=True
        )

        available_hours = st.number_input(
            "Available Study Hours",
            min_value=0.5,
            value=2.0,
            step=0.5
        )

        if st.button("Generate Study Schedule"):
            schedule = create_schedule(
                st.session_state.planner_tasks.copy(),
                available_hours
            )

            st.subheader("Your Study Schedule")

            st.dataframe(
                schedule,
                use_container_width=True
            )

    else:
        st.info("No tasks added yet.")
