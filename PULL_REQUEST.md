# Pull Request : Brique Task Service – Architecture Senior

## Contexte

Objectif : démontrer une brique fonctionnelle isolée avec rigueur architecturale senior, en opposition au code jetable produit par du « vibe coding ».

Périmètre : service de gestion de tâches (CRUD strict) côté serveur Python/FastAPI.

## Choix techniques

- **Séparation claire** : models (domain + DTOs sealed), repository (abstraction), service (logique pure), controllers minces.
- **Typage et modèles étanches** : Pydantic v2 avec `frozen=True` sur les DTOs, enums, value object `TaskId`, validateurs métier.
- **Invariants protégés** : titre non blanc, transitions contrôlées, timestamps automatiques.
- **Testabilité** : repository injectable, logique testée indépendamment de FastAPI.
- **Extensibilité** : prêt pour PostgreSQL (implémentation concrète du repository) et authentification sans refactor massif.

## Preuves d'exécution des tests

```
tests/test_task_service.py::test_create_task_success PASSED
tests/test_task_service.py::test_create_task_blank_title_rejected PASSED
tests/test_task_service.py::test_get_task_not_found PASSED
tests/test_task_service.py::test_list_tasks_empty PASSED
tests/test_task_service.py::test_list_tasks_filtered_by_status PASSED
tests/test_task_service.py::test_update_task_partial PASSED
tests/test_task_service.py::test_update_task_not_found PASSED
tests/test_task_service.py::test_delete_task_success PASSED
tests/test_task_service.py::test_delete_task_not_found PASSED
tests/test_task_service.py::test_update_blank_title_rejected PASSED

============================== 10 passed in 0.11s ==============================
```

100 % de succès. Aucun commit sans suite verte.

## Fichiers principaux

- `app/models.py` : modèles domain + DTOs sealed
- `app/services/task_service.py` : logique métier
- `app/repositories/task_repository.py` : abstraction
- `tests/test_task_service.py` : couverture systématique

Review bienvenue sur les choix d'architecture et les points d'extension.
