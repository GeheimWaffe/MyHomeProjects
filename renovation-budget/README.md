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
