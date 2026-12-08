import csv
from pathlib import Path
import pytest
from zomboid_core import (
    CSVDataReader,
    InventoryService,
    JSONDataReader,
    ReaderFactory,
    SQLiteItemRepository,
    XMLDataReader,
)


@pytest.fixture
def sample_csv(tmp_path: Path) -> Path:
    file_path = tmp_path / "inventory.csv"
    rows = [
        ["ID", "Name", "Type", "Condition", "Amount"],
        ["1", "Hummer", "Tool", "Mint", "10"],
        ["2", "Nails", "Fasteners", "Good", "450"],
        ["2", "Nails", "Fasteners", "Bad", "100"],
        ["3", "Rope", "Gear", "Average", "40"],
    ]
    with file_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(rows)
    return file_path


def test_csv_reader_stream_and_all(sample_csv: Path):
    reader = CSVDataReader()
    items = reader.read_all(sample_csv)
    assert len(items) == 4
    assert items[0].name == "Hummer"
    assert items[1].amount == 450


def test_reader_factory(sample_csv: Path):
    assert isinstance(ReaderFactory.get_reader(sample_csv), CSVDataReader)
    assert isinstance(ReaderFactory.get_reader("items.json"), JSONDataReader)
    assert isinstance(ReaderFactory.get_reader("items.xml"), XMLDataReader)
    with pytest.raises(ValueError):
        ReaderFactory.get_reader("items.yaml")


def test_future_readers_not_implemented():
    with pytest.raises(NotImplementedError):
        JSONDataReader().read_all("dummy.json")
    with pytest.raises(NotImplementedError):
        XMLDataReader().read_all("dummy.xml")


def test_pagination_large_dataset(tmp_path: Path):
    large_csv = tmp_path / "large.csv"
    with large_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Name", "Type", "Condition", "Amount"])
        for idx in range(1, 1005):
            writer.writerow([idx, f"Item_{idx}", "Supply", "Good", 5])

    service = InventoryService(source=large_csv)
    page_items, total_items, total_pages = service.get_paginated_items(page=2, page_size=100)
    assert total_items == 1004
    assert total_pages == 11
    assert len(page_items) == 100
    assert page_items[0].id == 101


def test_get_by_id_and_search(sample_csv: Path):
    service = InventoryService(source=sample_csv)
    nails_by_id = service.get_item_by_id(2)
    assert len(nails_by_id) == 2

    search_res = service.search_items_by_name("hum")
    assert len(search_res) == 1
    assert search_res[0].id == 1


def test_condition_percentages(sample_csv: Path):
    service = InventoryService(source=sample_csv)
    all_stats = service.get_all_condition_percentages()
    assert all_stats.total_amount == 600
    assert all_stats.percentages["Mint"] == pytest.approx(1.67, rel=1e-2)
    assert all_stats.percentages["Good"] == 75.0
    assert all_stats.percentages["Bad"] == pytest.approx(16.67, rel=1e-2)
    assert all_stats.percentages["Average"] == pytest.approx(6.67, rel=1e-2)

    nails_stats = service.get_item_condition_percentages("Nails")
    assert nails_stats.total_amount == 550
    assert nails_stats.percentages["Good"] == pytest.approx(81.82, rel=1e-2)
    assert nails_stats.percentages["Bad"] == pytest.approx(18.18, rel=1e-2)


def test_sqlite_repository_crud(tmp_path: Path, sample_csv: Path):
    db_file = str(tmp_path / "test.db")
    repo = SQLiteItemRepository(db_file)
    items = CSVDataReader().read_all(sample_csv)
    repo.seed_from_items(items)

    records, total = repo.get_paginated_with_record_ids(page=1, page_size=2)
    assert total == 4
    assert len(records) == 2

    created = repo.create_item(items[0])
    assert created["record_id"] == 5

    updated = repo.update_item(created["record_id"], items[1])
    assert updated["name"] == "Nails"

    assert repo.delete_item(created["record_id"]) is True
    assert repo.delete_item(9999) is False
