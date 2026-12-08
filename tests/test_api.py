from pathlib import Path
from fastapi.testclient import TestClient
import api
from zomboid_core import CSVDataReader, SQLiteItemRepository


def test_api_endpoints(tmp_path: Path, monkeypatch):
    test_db = str(tmp_path / "api_test.db")
    test_repo = SQLiteItemRepository(test_db)
    seed_items = CSVDataReader().read_all("data/items.csv")
    test_repo.seed_from_items(seed_items)
    monkeypatch.setattr(api, "repo", test_repo)

    client = TestClient(api.app)

    res_list = client.get("/api/items?page=1&page_size=5")
    assert res_list.status_code == 200
    body = res_list.json()
    assert len(body["items"]) == 5
    assert body["total_items"] == 10

    res_id = client.get("/api/items/2")
    assert res_id.status_code == 200
    assert len(res_id.json()) == 2

    res_search = client.get("/api/items/search?name=Nails")
    assert res_search.status_code == 200
    assert len(res_search.json()) == 2

    res_stats = client.get("/api/stats?name=Nails")
    assert res_stats.status_code == 200
    assert res_stats.json()["total_amount"] == 550

    res_create = client.post(
        "/api/items",
        json={
            "id": 99,
            "name": "Medkit",
            "item_type": "Medical",
            "condition": "Mint",
            "amount": 12,
        },
    )
    assert res_create.status_code == 201
    rec_id = res_create.json()["record_id"]

    res_update = client.put(
        f"/api/items/{rec_id}",
        json={
            "id": 99,
            "name": "Medkit Pro",
            "item_type": "Medical",
            "condition": "Good",
            "amount": 10,
        },
    )
    assert res_update.status_code == 200
    assert res_update.json()["name"] == "Medkit Pro"

    res_delete = client.delete(f"/api/items/{rec_id}")
    assert res_delete.status_code == 204
