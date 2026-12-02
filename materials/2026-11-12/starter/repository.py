class MemoryTaskRepository:
    def __init__(self):
        self._tasks = []
        self._next_id = 1

    def add(self, title):
        task = {"id": self._next_id, "title": title}
        self._tasks.append(task)
        self._next_id += 1
        return task.copy()

    def list_all(self):
        return [task.copy() for task in self._tasks]
