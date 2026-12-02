"""Reading-list rules, independent of SQL and command-line formatting."""


class ReadingService:
    def __init__(self, repository):
        self.repository = repository

    def add(self, title):
        cleaned = title.strip()
        if not 1 <= len(cleaned) <= 40:
            raise ValueError("标题清理后需要有 1–40 个 Unicode 码点")
        return self.repository.add(cleaned)

    def list_all(self):
        return self.repository.list_all()

    def mark_read(self, reading_id):
        if type(reading_id) is not int or reading_id <= 0:
            raise ValueError("编号需要是正整数")
        return self.repository.mark_read(reading_id)
