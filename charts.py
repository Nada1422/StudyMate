import plotly.express as px
import pandas as pd


def plot_hours_by_subject(hours_df):
    if hours_df is None or hours_df.empty:
        return None

    fig = px.bar(
        hours_df,
        x="subject",
        y="hours",
        title="Study Hours by Subject",
        labels={
            "subject": "Subject",
            "hours": "Study Hours"
        }
    )

    return fig


def plot_study_trend(trend_df):
    if trend_df is None or trend_df.empty:
        return None

    fig = px.line(
        trend_df,
        x="date",
        y="hours",
        title="Daily Study Hours Trend",
        markers=True,
        labels={
            "date": "Date",
            "hours": "Study Hours"
        }
    )

    return fig


def plot_task_status(tasks_df):
    if tasks_df is None or tasks_df.empty:
        return None

    if "status" not in tasks_df.columns:
        return None

    status_counts = tasks_df["status"].value_counts().reset_index()
    status_counts.columns = ["status", "count"]

    fig = px.pie(
        status_counts,
        names="status",
        values="count",
        title="Tasks Completion Status",
        hole=0.4
    )

    return fig

def plot_study_consistency(consistency_data):
    if not consistency_data:
        return None

    consistency_df = pd.DataFrame({
        "Day Type": ["Study Days", "Missed Days"],
        "Days": [
            consistency_data["study_days"],
            consistency_data["missed_days"]
        ]
    })

    fig = px.bar(
        consistency_df,
        x="Day Type",
        y="Days",
        title="Study Consistency",
        text="Days"
    )

    return fig
def plot_weekly_study_hours(weekly_df):
    if weekly_df is None or weekly_df.empty:
        return None

    fig = px.bar(
        weekly_df,
        x="week_start",
        y="hours",
        title="Weekly Study Hours",
        labels={
            "week_start": "Week Starting",
            "hours": "Study Hours"
        },
        text="hours"
    )

    fig.update_layout(
        xaxis_title="Week",
        yaxis_title="Total Study Hours"
    )

    return fig
