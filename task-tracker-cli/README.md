# Task Tracker CLI

A command-line tool to track tasks and manage a to-do list. Tasks are stored in a `tasks.json` file in the current directory, created automatically on first use. Built with Python's standard library only — no external dependencies.

Project idea from [roadmap.sh](https://roadmap.sh/projects/task-tracker).

## Usage

From inside this folder, run commands via `task-cli` (Windows: `.\task-cli.bat`; macOS/Linux: `./task-cli.bat` won't work — use `python3 task_cli.py` instead, or write a shell wrapper). You can also always fall back to `python task_cli.py <command> [arguments]` directly.

```bash
# Adding a new task
task-cli add "Buy groceries"
# Output: Task added successfully (ID: 1)

# Updating and deleting tasks
task-cli update 1 "Buy groceries and cook dinner"
task-cli delete 1

# Marking a task as in progress or done
task-cli mark-in-progress 1
task-cli mark-done 1

# Listing all tasks
task-cli list

# Listing tasks by status
task-cli list done
task-cli list todo
task-cli list in-progress
```

On Windows PowerShell/cmd, prefix with `.\`: `.\task-cli.bat add "Buy groceries"`.

## Task properties

Each task stored in `tasks.json` has:

- `id` — unique identifier
- `description` — short description of the task
- `status` — `todo`, `in-progress`, or `done`
- `createdAt` — ISO 8601 timestamp of creation
- `updatedAt` — ISO 8601 timestamp of last update

## Error handling

The CLI exits with a non-zero status and a message on `stderr` for: missing/incorrect arguments, unknown commands, non-numeric or nonexistent task IDs, empty descriptions, and a corrupted `tasks.json`.
