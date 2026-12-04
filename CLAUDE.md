# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Projet

Gestionnaire de tâches en Python pur (bibliothèque standard uniquement, aucune dépendance, Python ≥ 3.10). C'est un projet d'entraînement pour le cours Claude Code 101 : il est volontairement minimal, et la fin du `README.md` liste les exercices restants. Le code, les messages et l'interface sont en français.

## Commandes

```bash
python3 -m unittest discover -s tests -v              # tous les tests
python3 -m unittest tests.test_storage                # un fichier
python3 -m unittest tests.test_cli.CliTest.test_add_then_list   # un seul test

python3 -m todo add Mon titre | list | done 1 | undone 1 | delete 1   # CLI
python3 -m todo.web                                    # interface web sur http://localhost:8000
```

Variables d'environnement : `TODO_FILE` (fichier JSON des tâches, par défaut `~/.todo.json`) et `PORT` (serveur web, par défaut 8000). Pas de linter ni d'étape de build.

## Architecture

Deux interfaces partagent la même couche de stockage et le même fichier JSON :

- `todo/storage.py` (`TaskStore`) : seule source de vérité. Chaque opération (`add`, `set_done`, `mark_done`, `mark_undone`, `delete`) relit tout le fichier, le modifie et le réécrit en entier. Un identifiant inconnu lève `KeyError`, que la CLI traduit en code de sortie 1 et le web en réponse 404.
- `todo/cli.py` : sous-commandes `argparse`. Une nouvelle commande demande d'ajouter le sous-parseur dans `build_parser()` et une branche dans `main()`.
- `todo/web.py` : `ThreadingHTTPServer` de la bibliothèque standard, routage manuel dans `do_GET`, `do_POST` et `do_DELETE` (expressions régulières sur `self.path`). Le `store` est créé au niveau du module, à l'import. API JSON : `GET/POST /api/tasks`, `POST /api/tasks/<id>/done|undone`, `DELETE /api/tasks/<id>`.
- `todo/static/index.html` : toute l'interface (HTML, CSS, JS) dans un seul fichier, sans framework. Les couleurs sont des variables CSS sur `:root`, redéfinies pour le thème sombre. Après chaque action, `run()` recharge la liste complète depuis l'API.

Une nouvelle fonctionnalité touche en général les trois couches : `TaskStore`, puis la route web et/ou la commande CLI, puis l'interface.

## Tests

Les tests isolent le stockage dans un dossier temporaire :
- `test_storage.py` instancie `TaskStore` sur un chemin temporaire.
- `test_cli.py` remplace `TODO_FILE` avec `mock.patch.dict(os.environ, ...)` et appelle `main([...])` en capturant la sortie standard.
- `test_web.py` remplace `web.store` avec `mock.patch.object`, puis lance un vrai serveur sur le port 0 dans un thread.

## Limites connues (laissées comme exercices)

Aucun verrou autour de lecture-modification-écriture alors que le serveur traite les requêtes en parallèle, et l'écriture n'est pas atomique. Un corps JSON mal formé fait planter le handler au lieu de renvoyer 400. Les routes comparent `self.path` brut, donc une adresse avec `?…` renvoie 404.
