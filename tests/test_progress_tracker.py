from progress_tracker import calculate_progress


def test_all_tasks_completed():
    tasks = [
        {"name": "Math", "status": "Completed"},
        {"name": "Python", "status": "Completed"}
    ]

    assert calculate_progress(tasks) == 100


def test_half_tasks_completed():
    tasks = [
        {"name": "Math", "status": "Completed"},
        {"name": "Python", "status": "Not Completed"}
    ]

    assert calculate_progress(tasks) == 50


def test_no_tasks_completed():
    tasks = [
        {"name": "Math", "status": "Not Completed"},
        {"name": "Python", "status": "Not Completed"}
    ]

    assert calculate_progress(tasks) == 0


def test_empty_tasks():
    tasks = []

    assert calculate_progress(tasks) == 0
