import json
import os


class TaskManager:
    VALID_DAYS = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
        "General",
    ]

    def __init__(self, storage_file="tasks.json"):
        self.storage_file = storage_file
        self.tasks = self._load_tasks()

    def _load_tasks(self):
        """Load tasks from JSON file or initialize empty day buckets."""
        default_structure = {day: [] for day in self.VALID_DAYS}
        if not os.path.exists(self.storage_file):
            return default_structure

        try:
            with open(self.storage_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                # Ensure all expected keys exist
                for day in self.VALID_DAYS:
                    if day not in data or not isinstance(data[day], list):
                        data[day] = []
                return data
        except (json.JSONDecodeError, OSError):
            return default_structure

    def _save_tasks(self):
        """Persist current tasks dictionary to JSON."""
        with open(self.storage_file, "w", encoding="utf-8") as f:
            json.dump(self.tasks, f, indent=2)

    def normalize_day(self, day_input):
        """Normalize user day input (case-insensitive) to canonical key."""
        if not day_input:
            return None
        cleaned = day_input.strip().capitalize()
        return cleaned if cleaned in self.VALID_DAYS else None

    def add_task(self, day, description):
        """Add a new pending task to the specified day or General list."""
        canonical_day = self.normalize_day(day)
        if not canonical_day:
            raise ValueError(f"Invalid day '{day}'. Choose from: {', '.join(self.VALID_DAYS)}")
        if not description or not description.strip():
            raise ValueError("Task description cannot be empty.")

        task_entry = {
            "description": description.strip(),
            "done": False,
        }
        self.tasks[canonical_day].append(task_entry)
        self._save_tasks()
        return len(self.tasks[canonical_day]) - 1

    def mark_done(self, day, index):
        """Mark an existing task at the given index as Done."""
        canonical_day = self.normalize_day(day)
        if not canonical_day:
            raise ValueError(f"Invalid day '{day}'.")
        self._validate_index(canonical_day, index)

        self.tasks[canonical_day][index]["done"] = True
        self._save_tasks()

    def edit_task(self, day, index, new_description):
        """Update the description of an existing task."""
        canonical_day = self.normalize_day(day)
        if not canonical_day:
            raise ValueError(f"Invalid day '{day}'.")
        self._validate_index(canonical_day, index)
        if not new_description or not new_description.strip():
            raise ValueError("New task description cannot be empty.")

        self.tasks[canonical_day][index]["description"] = new_description.strip()
        self._save_tasks()

    def _validate_index(self, canonical_day, index):
        if not isinstance(index, int) or index < 0 or index >= len(self.tasks[canonical_day]):
            raise IndexError(f"Task index {index} out of range for {canonical_day}.")

    def format_day_tasks(self, canonical_day, indent=""):
        """Return formatted lines for a single day's tasks."""
        lines = []
        for idx, task in enumerate(self.tasks[canonical_day]):
            status = "Done" if task["done"] else "Pending"
            lines.append(f"{indent}{idx}: {task['description']} - {status}")
        return lines

    def view_tasks(self, day=None):
        """Return formatted output for a specific day or the entire week."""
        if day and day.strip():
            canonical_day = self.normalize_day(day)
            if not canonical_day:
                raise ValueError(f"Invalid day '{day}'.")
            lines = self.format_day_tasks(canonical_day, indent="")
            return "\n".join(lines) if lines else f"No tasks for {canonical_day}."

        output_lines = []
        for d in self.VALID_DAYS:
            output_lines.append(f"{d}:")
            output_lines.extend(self.format_day_tasks(d, indent="  "))
        return "\n".join(output_lines)


def run_cli():
    manager = TaskManager()

    while True:
        command = input("Enter command (add/edit/done/view/quit): ").strip().lower()

        if command == "quit":
            break

        elif command == "add":
            day = input("Enter day: ")
            task_desc = input("Enter task: ")
            try:
                manager.add_task(day, task_desc)
            except ValueError as e:
                print(f"Error: {e}")

        elif command == "done":
            day = input("Enter day: ")
            index_str = input("Enter task index: ")
            try:
                index = int(index_str)
                manager.mark_done(day, index)
            except (ValueError, IndexError) as e:
                print(f"Error: {e}")

        elif command == "edit":
            day = input("Enter day: ")
            index_str = input("Enter task index: ")
            new_desc = input("Enter new task: ")
            try:
                index = int(index_str)
                manager.edit_task(day, index, new_desc)
            except (ValueError, IndexError) as e:
                print(f"Error: {e}")

        elif command == "view":
            day = input("Enter day (or leave blank to view all): ")
            try:
                result = manager.view_tasks(day)
                if result:
                    print(result)
            except ValueError as e:
                print(f"Error: {e}")

        else:
            print("Unknown command. Please enter add, edit, done, view, or quit.")


if __name__ == "__main__":
    run_cli()
