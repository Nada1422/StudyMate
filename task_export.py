
import csv
import io


def export_tasks_to_csv(tasks):
    output = io.StringIO(newline="")
    writer = csv.writer(output)

    writer.writerow([
        "Task Title",
        "Description",
        "Subject Code",
        "Subject Name",
        "Deadline",
        "Priority",
        "Status"
    ])

    for task in tasks:
        writer.writerow([
            task[1],
            task[2] or "",
            task[4],
            task[5],
            task[6],
            task[7],
            task[8]
        ])

    return output.getvalue().encode("utf-8-sig")
