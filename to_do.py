"""JSON-backed, user-specific command-line to-do list.

Run: python to_do.py
Set TODO_DATA_FILE to override the default JSON file.
"""
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any

FILE_NAME = Path(os.environ.get("TODO_DATA_FILE", "listdoc.json"))


def timestamp() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


class ToDo:
    """Manage one user's tasks while preserving the existing JSON layout."""

    def __init__(self, user: str, file_name: Path = FILE_NAME):
        self.user = user.strip()
        if not self.user:
            raise ValueError("A user name is required.")

        self.file_name = Path(file_name)
        self.all_users = self._load_users()
        self.track_list = self.all_users.setdefault(self.user, [])

    def _load_users(self) -> dict[str, list[dict[str, Any]]]:
        try:
            with self.file_name.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except FileNotFoundError:
            return {}
        except json.JSONDecodeError as exc:
            raise ValueError(f"To-do data contains invalid JSON: {self.file_name}") from exc

        if not isinstance(data, dict):
            raise ValueError("To-do data must be a JSON object keyed by user name.")

        for username, tasks in data.items():
            if not isinstance(username, str) or not isinstance(tasks, list):
                raise ValueError("Each user must have a list of tasks.")
            for task in tasks:
                self._validate_task(task)
        return data

    @staticmethod
    def _validate_task(task: dict[str, Any]) -> None:
        if not isinstance(task, dict):
            raise ValueError("Each task must be a JSON object.")
        if not isinstance(task.get("Item"), str) or not task["Item"].strip():
            raise ValueError("Each task must have a non-empty Item.")
        if not isinstance(task.get("Completed"), bool):
            raise ValueError("Each task must have a boolean Completed value.")
        if not isinstance(task.get("DateAdded"), str):
            raise ValueError("Each task must have a DateAdded value.")

    def saveList(self) -> None:
        self.all_users[self.user] = self.track_list
        temporary_path = self.file_name.with_name(self.file_name.name + ".tmp")
        with temporary_path.open("w", encoding="utf-8") as file:
            json.dump(self.all_users, file, indent=4, ensure_ascii=False)
            file.write("\n")
        temporary_path.replace(self.file_name)

    def add_item(self, item: str) -> dict[str, Any]:
        value = item.strip()
        if not value:
            raise ValueError("Task description cannot be empty.")
        task = {"Item": value, "Completed": False, "DateAdded": timestamp()}
        self.track_list.append(task)
        self.saveList()
        return task

    def _get_task(self, number: int) -> dict[str, Any]:
        if isinstance(number, bool) or not isinstance(number, int):
            raise ValueError("Task number must be an integer.")
        if number < 1 or number > len(self.track_list):
            raise ValueError("Task number is out of range.")
        return self.track_list[number - 1]

    def mark_item(self, number: int, completed: bool) -> dict[str, Any]:
        if not isinstance(completed, bool):
            raise ValueError("Completion status must be true or false.")
        task = self._get_task(number)
        task["Completed"] = completed
        if completed:
            task["DateCompleted"] = timestamp()
        else:
            task.pop("DateCompleted", None)
        self.saveList()
        return task

    def edit_item(self, number: int, new_text: str) -> dict[str, Any]:
        value = new_text.strip()
        if not value:
            raise ValueError("Task description cannot be empty.")
        task = self._get_task(number)
        task["Item"] = value
        task["EditedTime"] = timestamp()
        self.saveList()
        return task

    def delete_item(self, number: int) -> dict[str, Any]:
        self._get_task(number)
        task = self.track_list.pop(number - 1)
        self.saveList()
        return task

    def search_items(self, query: str, field: str = "item") -> list[dict[str, Any]]:
        term = query.strip().casefold()
        if not term:
            raise ValueError("Search query cannot be empty.")
        if field not in {"item", "date", "completed"}:
            raise ValueError("Search field must be item, date, or completed.")

        if field == "item":
            return [task for task in self.track_list if term in task["Item"].casefold()]
        if field == "date":
            return [task for task in self.track_list if term in task["DateAdded"].casefold()]
        return [
            task for task in self.track_list
            if str(task["Completed"]).casefold() == term
        ]

    def viewList(self) -> list[dict[str, Any]]:
        return list(self.track_list)


def display_tasks(tasks: list[dict[str, Any]]) -> None:
    if not tasks:
        print("No tasks found.")
        return
    for number, task in enumerate(tasks, start=1):
        status = "Completed" if task["Completed"] else "Not completed"
        print(f"{number}. {task['Item']} | {status} | Added: {task['DateAdded']}")


def run_cli() -> None:
    username = input("What's your name? ").strip()
    try:
        tracker = ToDo(username)
    except (ValueError, OSError) as exc:
        print(f"Unable to open your to-do list: {exc}")
        return

    print(f"Welcome, {tracker.user}!")
    actions = {
        "1": "Add a task",
        "2": "View tasks",
        "3": "Mark a task complete/incomplete",
        "4": "Search tasks",
        "5": "Edit a task",
        "6": "Delete a task",
        "7": "Exit",
    }

    while True:
        print("\n" + "-" * 34)
        print("TO-DO LIST".center(34))
        print("-" * 34)
        for number, label in actions.items():
            print(f"{number}. {label}")

        choice = input("Choose an option: ").strip()
        try:
            if choice == "1":
                tracker.add_item(input("Task description: "))
                print("Task added.")

            elif choice == "2":
                display_tasks(tracker.viewList())

            elif choice == "3":
                display_tasks(tracker.viewList())
                number = int(input("Task number: "))
                status = input("Completed? (y/n): ").strip().lower()
                if status not in {"y", "n"}:
                    print("Enter y or n.")
                    continue
                tracker.mark_item(number, status == "y")
                print("Task status updated.")

            elif choice == "4":
                field = input("Search by item, date, or completed: ").strip().lower()
                query = input("Search term: ")
                display_tasks(tracker.search_items(query, field))

            elif choice == "5":
                display_tasks(tracker.viewList())
                number = int(input("Task number to edit: "))
                tracker.edit_item(number, input("New task description: "))
                print("Task updated.")

            elif choice == "6":
                display_tasks(tracker.viewList())
                number = int(input("Task number to delete: "))
                deleted = tracker.delete_item(number)
                print(f"Deleted: {deleted['Item']}")

            elif choice == "7":
                print("Goodbye!")
                break

            else:
                print("Choose a number from 1 to 7.")

        except (ValueError, OSError) as exc:
            print(f"Operation failed: {exc}")


if __name__ == "__main__":
    run_cli()
