# Budget travaux

Application web locale (Streamlit) pour estimer les coûts d'un projet de travaux, rapprocher
les devis reçus, déclarer les financements et savoir *combien on met sur la table, et quand*.

Documents de référence : `user_stories/` (besoins et règles de gestion),
`data_model/DataModel.puml` (modèle de données), `docs/architecture.md` (architecture).

## Développement

```bash
uv sync                # installe l'environnement à partir de uv.lock
uv run pytest          # tests
uv run lint-imports    # règle de dépendance de l'architecture
uv run ruff check .    # lint
```

## Lancer l'application (développement)

```bash
uv run streamlit run src/budget_travaux/streamlit_app.py
```

Streamlit lit `.streamlit/config.toml` : l'application n'écoute que sur `127.0.0.1:8501`.
La base et les journaux sont créés au premier lancement dans `~/.local/share/budget-travaux/`
et `~/.local/state/budget-travaux/` (voir `.env.example` pour les changer).

## Sauvegarde et restauration de la base

```bash
uv run python scripts/sauvegarder.py   # copie datée dans <données>/sauvegardes (30 conservées)
uv run python scripts/restaurer.py     # restaure la plus récente (arrêter l'application avant)
```

La restauration conserve l'ancienne base à côté (`budget_avant-restauration_*.db`).

## Organisation du code

```
src/budget_travaux/
├── domain/      # règles pures, aucune dépendance externe
├── ports/       # interfaces vers la base et le système
├── services/    # cas d'usage, commandes et vues
├── adapters/    # SQLAlchemy, horloge, identifiants
├── ui/          # IHM (Streamlit)
├── config.py    # configuration par variables d'environnement
└── bootstrap.py # assemblage unique des blocs
```
