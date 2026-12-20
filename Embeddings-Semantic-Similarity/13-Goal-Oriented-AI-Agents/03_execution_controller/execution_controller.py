import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "02_task_manager"))


from task_manager import TaskStatus, TaskManager

class ExecutionController:

    def __init__(self, task_manager):
        self.task_manager = task_manager

    def are_depedencies_completed(self, task):
        dependencies = task.get("dependencies", [])

        for dependency_id in dependencies:

            dependency_task = self.task_manager.get_task_by_id(dependency_id)

            if dependency_task is None:
                return False

            if dependency_task["status"] != TaskStatus.Completed.value:
                return False

        return True

    def get_next_task(self):

        pending_tasks = self.task_manager.get_tasks_by_status(TaskStatus.PENDING.value)

        priority_order = {
            "High": 1,
            "Medium": 2,
            "Low": 3,
        }

        pending_tasks.sort(
            key=lambda task: priority_order.get(
                task.get("priority", "Low"), 3
            ),
        )

        for task in pending_tasks:
            if self.are_depedencies_completed(task):
                return task
        return None


    def execute_task(self, task):
        task_id = task.get("task_id")
        print(f"\nExecuting task: {task['title']}")

        self.task_manager.update_task_status(task_id, TaskStatus.IN_PROGRESS.value)

        print ("Performing task....")

        self.task_manager.update_task_status(task_id, TaskStatus.COMPLETED.value)

        print(f"Task {task_id} completed successfully.")


    def run(self):

        print("\n ================ Agent execution started ============== ")

        while True:
            next_task = self.get_next_task()
            if next_task is None:
                break

            self.execute_task(next_task)
            self.task_manager.display_tasks()

        print("\n ================ Execution FINISHED ============== ")

        print(f"Final Progress: "
              f"{self.task_manager.calculate_progress()}%")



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
    controller = ExecutionController(manager)
    controller.run()