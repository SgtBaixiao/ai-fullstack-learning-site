"""Select individual readings within a per-item budget, not a total plan."""


class ReadingService:
    def __init__(self, repository):
        self.repository = repository

    def select(self, budget, unread_only=False):
        if type(budget) is not int or not 0 <= budget <= 60:
            raise ValueError("每篇上限需要是 0–60 的整数，排除布尔值")
        # Exercise: validate unread_only and propagate it to the repository.
        rows = self.repository.list_readings()
        selected = []
        for row in rows:
            if row["minutes"] < budget:
                selected.append(row)
        return selected
