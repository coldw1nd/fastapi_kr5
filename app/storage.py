class Storage:
    def __init__(self):
        self.tasks = {}
        self._id_counter = 1

    def clear(self):
        self.tasks = {}
        self._id_counter = 1

    def add_task(self, task_data: dict) -> dict:
        task_id = self._id_counter
        self._id_counter += 1
        task = {"id": task_id, **task_data}
        self.tasks[task_id] = task
        return task

    def get_task(self, task_id: int):
        return self.tasks.get(task_id)

    def delete_task(self, task_id: int):
        if task_id in self.tasks:
            del self.tasks[task_id]

    def get_all(self):
        return list(self.tasks.values())

db = Storage()