from planner import sort_tasks, create_schedule


def test_sort_tasks_by_priority():
    tasks = [
        {"name": "Math", "priority": "low"},
        {"name": "Python", "priority": "high"},
        {"name": "Database", "priority": "medium"}
    ]

    result = sort_tasks(tasks)

    assert result[0]["name"] == "Python"
    assert result[1]["name"] == "Database"
    assert result[2]["name"] == "Math"


def test_create_schedule_respects_available_hours():
    tasks = [
        {
            "name": "Python",
            "subject": "Programming",
            "priority": "high",
            "hours": 3
        },
        {
            "name": "Math",
            "subject": "Math",
            "priority": "medium",
            "hours": 2
        }
    ]

    schedule = create_schedule(tasks, 4)

    total_hours = sum(task["hours"] for task in schedule)

    assert total_hours == 4


def test_create_schedule_with_zero_hours():
    tasks = [
        {
            "name": "Python",
            "subject": "Programming",
            "priority": "high",
            "hours": 3
        }
    ]

    schedule = create_schedule(tasks, 0)

    assert schedule == []
