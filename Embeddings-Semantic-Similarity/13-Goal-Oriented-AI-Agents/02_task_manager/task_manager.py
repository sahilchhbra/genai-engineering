from enum import Enum

class TaskStatus(Enum):
    PENDING = "Pending"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"
    FAILED = "Failed"

class TaskManager:

    def __init__(self, tasks):
        self.tasks = tasks

        for task in self.tasks:
            task["status"] = TaskStatus.PENDING.value


    def get_all_tasks(self):
        return self.tasks

    def get_task_by_id(self, task_id):
        for task in self.tasks:
            if task["task_id"] == task_id:
                return task
        return None

    def update_task_status(self, task_id, new_status):

        task = self.get_task_by_id(task_id)
        if task is None:
            print("Task not found")
            return False

        valid_statuses = [status.value for status in TaskStatus]

        if new_status not in valid_statuses:
            print ("Invalid task status")
            return False

        task["status"] = new_status
        print(f"Task {task_id} updated to {new_status}.")
        return True

    def get_tasks_by_status(self, status):
        return [
            task for task in self.tasks
            if task["status"] == status
        ]

    def calculate_progress(self):

        total_tasks = len(self.tasks)

        if total_tasks == 0:
            return 0

        completed_tasks = len(self.get_tasks_by_status(TaskStatus.COMPLETED.value))

        return round((completed_tasks / total_tasks) * 100, 2)

    def display_tasks(self):
        print("\n ============ TASK STATUS ==============")

        for task in self.tasks:
            print(f"Task ID: {task['task_id']}")
            print(f"Title: {task['title']}")
            print(f"Priority: {task['priority']}")
            print(f"Status: {task['status']}")
            print("-" * 35)

        print (f"\n Overall progress: {self.calculate_progress()}%")


if __name__ == "__main__":

    sample_tasks = [

        {
            "task_id": "T1",
            "title": "Review Interview Questions",
            "description": "Study common technical interview questions",
            "priority": "High",
            "dependencies": [],
            "estimated_hours": 2
        },
        {
            "task_id": "T2",
            "title": "Practice Coding Problems",
            "description": "Solve 5 coding problems from LeetCode",
            "priority": "High",
            "dependencies": [],
            "estimated_hours": 2
        },
        {
            "task_id": "T3",
            "title": "Prepare Common Algorithms",
            "description": "Review and practice common algorithms",
            "priority": "Medium",
            "dependencies": [],
            "estimated_hours": 1
        },
    ]

    manager = TaskManager(sample_tasks)

    manager.display_tasks()


    manager.update_task_status("T1", TaskStatus.COMPLETED.value)

    manager.update_task_status("T2", TaskStatus.IN_PROGRESS.value)


    manager.display_tasks()

    pending_tasks = manager.get_tasks_by_status(TaskStatus.PENDING.value)

    print("\n Pending tasks:")
    for task in pending_tasks:
        print(task["title"])
