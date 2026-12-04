# todo — projet d'entraînement Claude Code 101

Un petit gestionnaire de tâches en ligne de commande, en Python pur (aucune dépendance).

## Utilisation

```bash
python3 -m todo add Acheter du pain
python3 -m todo list
python3 -m todo done 1
python3 -m todo delete 1
```

Les tâches sont stockées dans `~/.todo.json` (modifiable avec la variable `TODO_FILE`).

## Interface web

```bash
python3 -m todo.web
```

Puis ouvre http://localhost:8000 dans ton navigateur (`PORT=9000 python3 -m todo.web` pour changer de port).
La version web et la ligne de commande partagent le même fichier de tâches.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Structure

```
todo/
  models.py    # la classe Task
  storage.py   # lecture/écriture JSON (TaskStore)
  cli.py       # commandes add / list / done / delete
  web.py       # petit serveur web + API JSON
  static/      # la page HTML (interface)
tests/         # tests unittest
```

## Idées d'exercices pour le cours

- Lancer `/init` pour générer un `CLAUDE.md`
- Ajouter une commande `undo` (remettre une tâche à « non terminée »)
- Ajouter une priorité (`--priority high|medium|low`) et trier `list` par priorité
- Ajouter `list --pending` pour n'afficher que les tâches non terminées
- Ajouter une commande `clear` qui supprime les tâches terminées
- Web : pouvoir décocher une tâche, filtrer « À faire / Terminées », modifier un titre
- Écrire les tests manquants (ex. `delete` avec un id inconnu)
