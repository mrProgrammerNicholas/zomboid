# Sequence Diagram — GET /api/stats (Condition Percentage Analytics)

## MermaidJS

```mermaid
sequenceDiagram
    actor Survivor
    participant ReactUI as React Front-End
    participant FastAPI as REST API (/api/stats)
    participant Repo as SQLiteItemRepository
    participant Service as InventoryService
    participant DB as SQLite Database

    Survivor->>ReactUI: Selects item filter or "All Items"
    ReactUI->>FastAPI: GET /api/stats?name=Nails
    FastAPI->>Repo: get_all()
    Repo->>DB: SELECT id, name, item_type, condition, amount FROM items
    DB-->>Repo: Result rows
    Repo-->>FastAPI: List[Item]
    FastAPI->>FastAPI: Filter items matching "Nails"
    FastAPI->>Service: calculate_condition_percentages(filtered_items)
    Service-->>FastAPI: ConditionStats(total_amount=550, percentages={Good: 81.82, Bad: 18.18})
    FastAPI-->>ReactUI: 200 OK (StatsResponse JSON)
    ReactUI-->>Survivor: Renders condition breakdown bars & percentages
```

## PlantUML

```plantuml
@startuml
actor Survivor
participant "React Front-End" as ReactUI
participant "REST API (/api/stats)" as FastAPI
participant "SQLiteItemRepository" as Repo
participant "InventoryService" as Service
database "SQLite Database" as DB

Survivor -> ReactUI: Selects item filter or "All Items"
ReactUI -> FastAPI: GET /api/stats?name=Nails
FastAPI -> Repo: get_all()
Repo -> DB: SELECT id, name, item_type, condition, amount FROM items
DB --> Repo: Result rows
Repo --> FastAPI: List<Item>
FastAPI -> FastAPI: Filter items matching "Nails"
FastAPI -> Service: calculate_condition_percentages(filtered_items)
Service --> FastAPI: ConditionStats(total_amount=550, percentages)
FastAPI --> ReactUI: 200 OK (StatsResponse JSON)
ReactUI --> Survivor: Renders condition breakdown bars & percentages
@enduml
```
