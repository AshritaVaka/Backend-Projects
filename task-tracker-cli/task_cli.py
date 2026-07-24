#!/usr/bin/env python3
import json
import os
import sys
from datetime import datetime, timezone

TASKS_FILE = os.path.join(os.getcwd(), "tasks.json")
VALID_STATUSES = ("todo", "in-progress", "done")


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def load_tasks():
    if not os.path.exists(TASKS_FILE):
        return []
    try:
        with open(TASKS_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return []
            return json.loads(content)
    except json.JSONDecodeError:
        print(f"Error: {TASKS_FILE} is corrupted or not valid JSON.", file=sys.stderr)
        sys.exit(1)


def save_tasks(tasks):
    with open(TASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2)


def next_id(tasks):
    if not tasks:
        return 1
    return max(task["id"] for task in tasks) + 1


def find_task(tasks, task_id):
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None


def parse_id(raw_id):
    try:
        return int(raw_id)
    except ValueError:
        print(f"Error: '{raw_id}' is not a valid task ID.", file=sys.stderr)
        sys.exit(1)


def cmd_add(args):
    if len(args) != 1:
        print("Usage: task-cli add \"<description>\"", file=sys.stderr)
        sys.exit(1)
    description = args[0].strip()
    if not description:
        print("Error: description cannot be empty.", file=sys.stderr)
        sys.exit(1)

    tasks = load_tasks()
    task = {
        "id": next_id(tasks),
        "description": description,
        "status": "todo",
        "createdAt": now_iso(),
        "updatedAt": now_iso(),
    }
    tasks.append(task)
    save_tasks(tasks)
    print(f"Task added successfully (ID: {task['id']})")


def cmd_update(args):
    if len(args) != 2:
        print("Usage: task-cli update <id> \"<new description>\"", file=sys.stderr)
        sys.exit(1)
    task_id = parse_id(args[0])
    description = args[1].strip()
    if not description:
        print("Error: description cannot be empty.", file=sys.stderr)
        sys.exit(1)

    tasks = load_tasks()
    task = find_task(tasks, task_id)
    if task is None:
        print(f"Error: no task found with ID {task_id}.", file=sys.stderr)
        sys.exit(1)

    task["description"] = description
    task["updatedAt"] = now_iso()
    save_tasks(tasks)
    print(f"Task {task_id} updated successfully")


def cmd_delete(args):
    if len(args) != 1:
        print("Usage: task-cli delete <id>", file=sys.stderr)
        sys.exit(1)
    task_id = parse_id(args[0])

    tasks = load_tasks()
    task = find_task(tasks, task_id)
    if task is None:
        print(f"Error: no task found with ID {task_id}.", file=sys.stderr)
        sys.exit(1)

    tasks = [t for t in tasks if t["id"] != task_id]
    save_tasks(tasks)
    print(f"Task {task_id} deleted successfully")


def cmd_mark(args, status):
    if len(args) != 1:
        print(f"Usage: task-cli mark-{status} <id>", file=sys.stderr)
        sys.exit(1)
    task_id = parse_id(args[0])

    tasks = load_tasks()
    task = find_task(tasks, task_id)
    if task is None:
        print(f"Error: no task found with ID {task_id}.", file=sys.stderr)
        sys.exit(1)

    task["status"] = status
    task["updatedAt"] = now_iso()
    save_tasks(tasks)
    print(f"Task {task_id} marked as {status}")


def cmd_list(args):
    if len(args) > 1:
        print("Usage: task-cli list [done|todo|in-progress]", file=sys.stderr)
        sys.exit(1)

    status_filter = None
    if len(args) == 1:
        status_filter = args[0]
        if status_filter not in VALID_STATUSES:
            print(f"Error: status must be one of {', '.join(VALID_STATUSES)}.", file=sys.stderr)
            sys.exit(1)

    tasks = load_tasks()
    if status_filter:
        tasks = [t for t in tasks if t["status"] == status_filter]

    if not tasks:
        print("No tasks found.")
        return

    for task in tasks:
        print(f"[{task['id']}] ({task['status']}) {task['description']}")
        print(f"    created: {task['createdAt']}  updated: {task['updatedAt']}")


def main():
    argv = sys.argv[1:]
    if not argv:
        print("Usage: task-cli <command> [arguments]", file=sys.stderr)
        print("Commands: add, update, delete, mark-in-progress, mark-done, list", file=sys.stderr)
        sys.exit(1)

    command, args = argv[0], argv[1:]

    if command == "add":
        cmd_add(args)
    elif command == "update":
        cmd_update(args)
    elif command == "delete":
        cmd_delete(args)
    elif command == "mark-in-progress":
        cmd_mark(args, "in-progress")
    elif command == "mark-done":
        cmd_mark(args, "done")
    elif command == "list":
        cmd_list(args)
    else:
        print(f"Error: unknown command '{command}'.", file=sys.stderr)
        print("Commands: add, update, delete, mark-in-progress, mark-done, list", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
