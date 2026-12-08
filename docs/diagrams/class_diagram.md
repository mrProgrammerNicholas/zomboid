# Class Diagram (MermaidJS & PlantUML)

## MermaidJS

```mermaid
classDiagram
    class Item {
        +int id
        +str name
        +str item_type
        +str condition
        +int amount
    }

    class ConditionStats {
        +int total_amount
        +Dict~str, float~ percentages
    }

    class DataReader {
        <<abstract>>
        +read_stream(source) Iterator~Item~*
        +read_all(source) List~Item~
    }

    class CSVDataReader {
        +str delimiter
        +read_stream(source) Iterator~Item~
    }

    class JSONDataReader {
        +read_stream(source) Iterator~Item~
    }

    class XMLDataReader {
        +read_stream(source) Iterator~Item~
    }

    class ReaderFactory {
        -dict _readers
        +get_reader(source) DataReader$
    }

    class ItemRepository {
        <<abstract>>
        +get_paginated(page, page_size) Tuple~List~Item~, int~*
        +get_by_id(item_id) List~Item~*
        +search_by_name(name) List~Item~*
        +get_all() List~Item~*
    }

    class SQLiteItemRepository {
        +str db_path
        +seed_from_items(items) None
        +get_paginated(page, page_size) Tuple~List~Item~, int~
        +get_by_id(item_id) List~Item~
        +search_by_name(name) List~Item~
        +get_all() List~Item~
        +create_item(item) dict
        +update_item(record_id, item) Optional~dict~
        +delete_item(record_id) bool
    }

    class InventoryService {
        +Path source
        +DataReader reader
        +get_paginated_items(page, page_size) Tuple~List~Item~, int, int~
        +get_item_by_id(item_id) List~Item~
        +search_items_by_name(query) List~Item~
        +calculate_condition_percentages(items) ConditionStats
        +get_all_condition_percentages() ConditionStats
        +get_item_condition_percentages(name) ConditionStats
    }

    DataReader <|-- CSVDataReader
    DataReader <|-- JSONDataReader
    DataReader <|-- XMLDataReader
    ReaderFactory ..> DataReader : creates
    ItemRepository <|-- SQLiteItemRepository
    InventoryService o-- DataReader : uses
    InventoryService ..> Item : processes
    InventoryService ..> ConditionStats : returns
    SQLiteItemRepository ..> Item : stores
```

## PlantUML

```plantuml
@startuml
skinparam classAttributeIconSize 0

class Item {
  +id: int
  +name: str
  +item_type: str
  +condition: str
  +amount: int
}

class ConditionStats {
  +total_amount: int
  +percentages: Dict<str, float>
}

abstract class DataReader {
  +{abstract} read_stream(source): Iterator<Item>
  +read_all(source): List<Item>
}

class CSVDataReader {
  +delimiter: str
  +read_stream(source): Iterator<Item>
}

class JSONDataReader {
  +read_stream(source): Iterator<Item>
}

class XMLDataReader {
  +read_stream(source): Iterator<Item>
}

class ReaderFactory {
  -_readers: dict
  +{static} get_reader(source): DataReader
}

abstract class ItemRepository {
  +{abstract} get_paginated(page, page_size): Tuple<List<Item>, int>
  +{abstract} get_by_id(item_id): List<Item>
  +{abstract} search_by_name(name): List<Item>
  +{abstract} get_all(): List<Item>
}

class SQLiteItemRepository {
  +db_path: str
  +seed_from_items(items): void
  +get_paginated(page, page_size): Tuple<List<Item>, int>
  +get_by_id(item_id): List<Item>
  +search_by_name(name): List<Item>
  +get_all(): List<Item>
  +create_item(item): dict
  +update_item(record_id, item): Optional<dict>
  +delete_item(record_id): bool
}

class InventoryService {
  +source: Path
  +reader: DataReader
  +get_paginated_items(page, page_size): Tuple<List<Item>, int, int>
  +get_item_by_id(item_id): List<Item>
  +search_items_by_name(query): List<Item>
  +calculate_condition_percentages(items): ConditionStats
  +get_all_condition_percentages(): ConditionStats
  +get_item_condition_percentages(name): ConditionStats
}

DataReader <|-- CSVDataReader
DataReader <|-- JSONDataReader
DataReader <|-- XMLDataReader
ReaderFactory ..> DataReader : instantiates
ItemRepository <|-- SQLiteItemRepository
InventoryService o-- DataReader
InventoryService ..> Item
InventoryService ..> ConditionStats
SQLiteItemRepository ..> Item
@enduml
```
