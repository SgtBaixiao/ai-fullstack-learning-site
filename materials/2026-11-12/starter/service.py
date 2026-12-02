class TaskService:
    def __init__(self, repository):
        self._repository = repository

    def create(self, title):
        cleaned_title = title.strip()
        if not cleaned_title:
            raise ValueError("标题不能为空")
        return self._repository.add(cleaned_title)

    def list_tasks(self):
        return self._repository.list_all()
