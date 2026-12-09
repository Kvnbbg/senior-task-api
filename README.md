# Senior Task API

> Rigueur architecturale senior contre le code jetable des « vibe coders ».

Brique fonctionnelle isolée : service de gestion de tâches avec typage strict, modèles étanches, séparation des responsabilités et tests unitaires à 100 %.

## Architecture

```
app/
├── models.py              # Domain entities + sealed DTOs (Pydantic v2, frozen)
├── repositories/
│   └── task_repository.py # Abstraction + InMemory impl (prêt pour PostgreSQL)
├── services/
│   └── task_service.py    # Logique métier pure, invariants, exceptions métier
└── main.py                # Controllers FastAPI minces + DI
tests/
└── test_task_service.py   # Couverture systématique de la logique
```

### Principes appliqués

- **Domain-Driven Design light** : entités, value objects (`TaskId` frozen), services.
- **Modèles étanches** : `TaskCreate`, `TaskUpdate`, `TaskResponse` en `frozen=True`. Validation stricte (titre non vide, enums).
- **Dependency Inversion** : `TaskRepository` abstract, injecté dans `TaskService`.
- **Pas de logique dans les controllers** : seulement orchestration HTTP ↔ service.
- **Erreurs métier explicites** : `TaskNotFoundError` mappée en 404.
- **Typage strict** : partout, compatible mypy (pas de `Any`).

## Choix techniques

- **Pydantic v2** : validation + sérialisation + immutabilité via `ConfigDict(frozen=True)`.
- **FastAPI** : OpenAPI automatique, DI native, réponses typées.
- **In-memory repository** : pour isolation et tests rapides. Remplaçable par SQLAlchemy + PostgreSQL sans toucher au service.
- **Pytest** : fixtures, 10 tests couvrant création, validation, filtres, update partiel, delete, cas d'erreur.

## Exécution

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=. pytest -v          # → 10 passed
uvicorn app.main:app --reload
```

## Preuves

Suite de tests : **10/10 passed**.

Ce code est conçu pour être maintenable, testable et extensible — l'opposé d'un prompt one-shot générant du code jetable.
