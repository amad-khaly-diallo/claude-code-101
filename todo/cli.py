import argparse
import os
import sys
from pathlib import Path

from .storage import DEFAULT_PATH, TaskStore


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="todo", description="Gestionnaire de tâches minimaliste")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Ajouter une tâche")
    add.add_argument("title", nargs="+", help="Titre de la tâche")

    sub.add_parser("list", help="Lister les tâches")

    done = sub.add_parser("done", help="Marquer une tâche comme terminée")
    done.add_argument("id", type=int)

    undone = sub.add_parser("undone", help="Remettre une tâche à faire")
    undone.add_argument("id", type=int)

    delete = sub.add_parser("delete", help="Supprimer une tâche")
    delete.add_argument("id", type=int)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    store = TaskStore(Path(os.environ.get("TODO_FILE", DEFAULT_PATH)))

    try:
        if args.command == "add":
            task = store.add(" ".join(args.title))
            print(f"Ajoutée : #{task.id} {task.title}")
        elif args.command == "list":
            tasks = store.load()
            if not tasks:
                print("Aucune tâche. Ajoute-en une avec : todo add <titre>")
            for t in tasks:
                mark = "x" if t.done else " "
                print(f"[{mark}] #{t.id} {t.title}")
        elif args.command == "done":
            task = store.mark_done(args.id)
            print(f"Terminée : #{task.id} {task.title}")
        elif args.command == "undone":
            task = store.mark_undone(args.id)
            print(f"À faire : #{task.id} {task.title}")
        elif args.command == "delete":
            store.delete(args.id)
            print(f"Supprimée : #{args.id}")
    except KeyError as exc:
        print(f"Erreur : {exc.args[0]}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
