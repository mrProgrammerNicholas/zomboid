# Zomboid Accounting System

System for tracking essential survival items during the Z32-19 epidemic.

## Structure

- `zomboid_core/`: Core library with extensible readers (`CSVDataReader`, `JSONDataReader`, `XMLDataReader`, `ReaderFactory`), streaming pagination for 100,000+ records, lookup/search, condition analytics, and SQLite repository.
- `tests/`: Automated unit and API tests (`pytest`).
- `cli.py`: Command-line interface exposing all library operations.
- `api.py`: FastAPI REST server duplicating CLI functions and providing full SQLite CRUD endpoints.
- `docs/diagrams/`:
  - `class_diagram.md` (MermaidJS & PlantUML)
  - `c4_model.puml` (C4-PlantUML Level 1 System Context & Level 2 Container)
  - `sequence_diagram.md` (MermaidJS & PlantUML)
- `docs/PRD.md`: Project Requirements Document.
- `frontend/`: React + Vite web application connected to the REST API.

## Quick Start

### Backend & Tests
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pytest
uvicorn api:app --reload
```

### CLI
```bash
python cli.py --file data/items.csv list --page 1 --page-size 10
python cli.py --file data/items.csv get --id 1
python cli.py --file data/items.csv search --name Nails
python cli.py --file data/items.csv stats
python cli.py --file data/items.csv stats --name Nails
```

### Front-End
```bash
cd frontend
npm install
npm run dev
```
