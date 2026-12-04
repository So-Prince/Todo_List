import json
import tempfile
import unittest
from pathlib import Path

from to_do import ToDo


class TodoListTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "tasks.json"
        self.todo = ToDo("Prince", self.data_file)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_task_persists_for_user(self):
        self.todo.add_item("Complete backend tests")
        saved = json.loads(self.data_file.read_text(encoding="utf-8"))
        self.assertEqual(saved["Prince"][0]["Item"], "Complete backend tests")

    def test_tasks_are_isolated_by_user(self):
        self.todo.add_item("Private task")
        another_user = ToDo("Another User", self.data_file)
        another_user.add_item("Other task")

        self.assertEqual([task["Item"] for task in self.todo.viewList()], ["Private task"])
        self.assertEqual([task["Item"] for task in another_user.viewList()], ["Other task"])

    def test_empty_task_is_rejected(self):
        with self.assertRaises(ValueError):
            self.todo.add_item("  ")

    def test_mark_complete_and_incomplete(self):
        self.todo.add_item("Write tests")
        task = self.todo.mark_item(1, True)
        self.assertTrue(task["Completed"])
        self.assertIn("DateCompleted", task)

        task = self.todo.mark_item(1, False)
        self.assertFalse(task["Completed"])
        self.assertNotIn("DateCompleted", task)

    def test_edit_task(self):
        self.todo.add_item("Old task")
        task = self.todo.edit_item(1, "Updated task")
        self.assertEqual(task["Item"], "Updated task")
        self.assertIn("EditedTime", task)

    def test_delete_task_persists(self):
        self.todo.add_item("Remove me")
        self.todo.delete_item(1)
        self.assertEqual(ToDo("Prince", self.data_file).viewList(), [])

    def test_search_task_is_case_insensitive(self):
        self.todo.add_item("Prepare Python tests")
        self.assertEqual(len(self.todo.search_items("PYTHON")), 1)

    def test_invalid_task_number_is_rejected(self):
        with self.assertRaises(ValueError):
            self.todo.mark_item(0, True)

    def test_malformed_json_is_not_overwritten(self):
        self.data_file.write_text("{bad json", encoding="utf-8")
        with self.assertRaises(ValueError):
            ToDo("Prince", self.data_file)


if __name__ == "__main__":
    unittest.main()
