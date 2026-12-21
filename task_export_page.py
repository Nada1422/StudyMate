
import streamlit as st
from database import get_tasks
from task_export import export_tasks_to_csv


def show():
    st.header("Export Study Tasks to CSV")

    st.write("Download all your study tasks as a CSV file.")

    tasks = get_tasks()

    if not tasks:
        st.info("No tasks available to export.")
        return

    st.success(f"{len(tasks)} tasks ready to export.")

    csv_data = export_tasks_to_csv(tasks)

    st.download_button(
        label="Download Tasks as CSV",
        data=csv_data,
        file_name="studymate_tasks.csv",
        mime="text/csv",
        key="export_tasks_csv"
    )
