# Project Requirements Document (PRD)
## Zomboid Accounting System

### 1. Background & Problem Statement
Following the outbreak of the Z32-19 pathogen—which causes irreversible central nervous system damage, heightened aggression, visual clouding, cognitive decline, extreme hunger/thirst, and uncontrolled stem cell proliferation—survivor communities must strictly track essential supplies. Survivors initially log items in Google Sheets and export them as `.csv` files. As stockpiles scale beyond 100,000 entries, manual spreadsheet inspection becomes slow and error-prone.

### 2. Goals & Objectives
- Provide a high-performance, memory-efficient Python library capable of streaming and paginating 100,000+ CSV records.
- Design an extensible reader interface (`DataReader`) allowing seamless addition of JSON and XML parsers without modifying business logic.
- Expose all core lookup and condition-analytics operations through a Terminal CLI and a FastAPI REST API.
- Persist inventory records in a relational database (SQLite) with full CRUD support.
- Deliver a responsive React web dashboard for non-technical community members.

### 3. Target Audience
- **Community Quartermasters**: Manage database records (add, edit, remove supplies) and monitor degradation rates.
- **Scavengers & Field Scouts**: Quickly query item availability by ID or name via web or CLI.

### 4. Functional Requirements

| ID | Feature | Description |
| :--- | :--- | :--- |
| FR-1 | CSV Streaming & Pagination | Read `.csv` files (`ID, Name, Type, Condition, Amount`) using generators to support 100,000+ rows with page/page-size navigation. |
| FR-2 | Extensible Format Architecture | Abstract `DataReader` base class and `ReaderFactory` supporting future `.json` and `.xml` implementations. |
| FR-3 | Lookup & Search | Retrieve exact matches by `ID` and case-insensitive partial matches by `Name`. |
| FR-4 | Condition Percentage Analytics | Calculate unit-weighted percentage distributions across conditions (`Mint`, `Good`, `Average`, `Bad`) globally and per item name. |
| FR-5 | Command-Line Interface | Terminal commands (`list`, `get`, `search`, `stats`) exposing all library functions. |
| FR-6 | REST API & Database CRUD | FastAPI endpoints mirroring CLI queries plus `POST`, `PUT`, `DELETE` backed by SQLite. |
| FR-7 | React Front-End | Interactive web UI consuming the REST API for browsing, filtering, statistics visualization, and CRUD forms. |

### 5. Non-Functional Requirements
- **Scalability**: Streaming file reads ensure constant $O(1)$ memory overhead during pagination regardless of CSV row count.
- **Testability**: Core library and API endpoints covered by automated `pytest` unit and integration tests.
- **Modularity**: Clear separation between data ingestion (`readers.py`), persistence (`repository.py`), domain logic (`service.py`), and presentation (`cli.py`, `api.py`, `frontend/`).

### 6. Milestones
1. **Step 0**: GitHub repository initialization and project scaffolding.
2. **Step 1**: Core CSV reader library, pagination, search, and unit test suite.
3. **Step 2**: Condition percentage analytics, CLI tool, and UML Class Diagrams.
4. **Step 3**: FastAPI REST server, SQLite CRUD persistence, C4 Model (Levels 1–2), Sequence Diagram, and PRD.
5. **Step 4**: React Front-End application integrated with the REST API.
