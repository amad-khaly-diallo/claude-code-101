import json
from pathlib import Path

from .models import Task

DEFAULT_PATH = Path.home() / ".todo.json"


class TaskStore:
    """Stocke les tâches dans un fichier JSON."""

    def __init__(self, path: Path = DEFAULT_PATH):
        self.path = Path(path)

    def load(self) -> list[Task]:
        if not self.path.exists():
            return []
        data = json.loads(self.path.read_text(encoding="utf-8"))
        return [Task.from_dict(item) for item in data]

    def save(self, tasks: list[Task]) -> None:
        payload = [t.to_dict() for t in tasks]
        self.path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    def add(self, title: str) -> Task:
        tasks = self.load()
        next_id = max((t.id for t in tasks), default=0) + 1
        task = Task(id=next_id, title=title)
        tasks.append(task)
        self.save(tasks)
        return task

    def set_done(self, task_id: int, done: bool) -> Task:
        tasks = self.load()
        for task in tasks:
            if task.id == task_id:
                task.done = done
                self.save(tasks)
                return task
        raise KeyError(f"Aucune tâche avec l'id {task_id}")

    def mark_done(self, task_id: int) -> Task:
        return self.set_done(task_id, True)

    def mark_undone(self, task_id: int) -> Task:
        return self.set_done(task_id, False)

    def delete(self, task_id: int) -> None:
        tasks = self.load()
        remaining = [t for t in tasks if t.id != task_id]
        if len(remaining) == len(tasks):
            raise KeyError(f"Aucune tâche avec l'id {task_id}")
        self.save(remaining)
