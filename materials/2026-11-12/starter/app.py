from repository import MemoryTaskRepository
from service import TaskService


def main():
    repository = MemoryTaskRepository()
    service = TaskService(repository)
    print("命令：add 标题 / list / quit")

    while True:
        line = input("task> ")
        if line == "quit":
            return
        if line == "list":
            tasks = service.list_tasks()
            if not tasks:
                print("暂无任务")
            for task in tasks:
                print(f'{task["id"]}: {task["title"]}')
        elif line == "add" or line.startswith("add "):
            try:
                task = service.create(line[4:])
                print(f'已创建 #{task["id"]}')
            except ValueError as error:
                print(f"错误：{error}")
        else:
            print("命令格式：add 标题 / list / quit")


if __name__ == "__main__":
    main()
