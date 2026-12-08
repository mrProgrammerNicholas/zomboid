from abc import ABC, abstractmethod
import sqlite3
from typing import List, Optional, Tuple
from .models import Item


class ItemRepository(ABC):
    @abstractmethod
    def get_paginated(self, page: int, page_size: int) -> Tuple[List[Item], int]:
        pass

    @abstractmethod
    def get_by_id(self, item_id: int) -> List[Item]:
        pass

    @abstractmethod
    def search_by_name(self, name: str) -> List[Item]:
        pass

    @abstractmethod
    def get_all(self) -> List[Item]:
        pass


class SQLiteItemRepository(ItemRepository):
    def __init__(self, db_path: str = "zomboid.db"):
        self.db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS items (
                    record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    item_type TEXT NOT NULL,
                    condition TEXT NOT NULL,
                    amount INTEGER NOT NULL
                )
                """
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_items_id ON items(id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_items_name ON items(name)")

    def seed_from_items(self, items: List[Item]) -> None:
        with self._connect() as conn:
            count = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
            if count == 0 and items:
                conn.executemany(
                    "INSERT INTO items (id, name, item_type, condition, amount) VALUES (?, ?, ?, ?, ?)",
                    [(i.id, i.name, i.item_type, i.condition, i.amount) for i in items],
                )

    def get_paginated(self, page: int = 1, page_size: int = 20) -> Tuple[List[Item], int]:
        offset = (max(1, page) - 1) * page_size
        with self._connect() as conn:
            total = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
            rows = conn.execute(
                "SELECT record_id, id, name, item_type, condition, amount FROM items LIMIT ? OFFSET ?",
                (page_size, offset),
            ).fetchall()
        items = [
            Item(
                id=row["id"],
                name=row["name"],
                item_type=row["item_type"],
                condition=row["condition"],
                amount=row["amount"],
            )
            for row in rows
        ]
        return items, total

    def get_paginated_with_record_ids(self, page: int = 1, page_size: int = 20) -> Tuple[List[dict], int]:
        offset = (max(1, page) - 1) * page_size
        with self._connect() as conn:
            total = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
            rows = conn.execute(
                "SELECT record_id, id, name, item_type, condition, amount FROM items LIMIT ? OFFSET ?",
                (page_size, offset),
            ).fetchall()
        records = [dict(row) for row in rows]
        return records, total

    def get_by_id(self, item_id: int) -> List[Item]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, name, item_type, condition, amount FROM items WHERE id = ?",
                (item_id,),
            ).fetchall()
        return [
            Item(
                id=row["id"],
                name=row["name"],
                item_type=row["item_type"],
                condition=row["condition"],
                amount=row["amount"],
            )
            for row in rows
        ]

    def search_by_name(self, name: str) -> List[Item]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, name, item_type, condition, amount FROM items WHERE LOWER(name) LIKE ?",
                (f"%{name.strip().lower()}%",),
            ).fetchall()
        return [
            Item(
                id=row["id"],
                name=row["name"],
                item_type=row["item_type"],
                condition=row["condition"],
                amount=row["amount"],
            )
            for row in rows
        ]

    def get_all(self) -> List[Item]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, name, item_type, condition, amount FROM items"
            ).fetchall()
        return [
            Item(
                id=row["id"],
                name=row["name"],
                item_type=row["item_type"],
                condition=row["condition"],
                amount=row["amount"],
            )
            for row in rows
        ]

    def create_item(self, item: Item) -> dict:
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO items (id, name, item_type, condition, amount) VALUES (?, ?, ?, ?, ?)",
                (item.id, item.name, item.item_type, item.condition, item.amount),
            )
            record_id = cursor.lastrowid
        return {
            "record_id": record_id,
            "id": item.id,
            "name": item.name,
            "item_type": item.item_type,
            "condition": item.condition,
            "amount": item.amount,
        }

    def update_item(self, record_id: int, item: Item) -> Optional[dict]:
        with self._connect() as conn:
            cursor = conn.execute(
                """
                UPDATE items
                SET id = ?, name = ?, item_type = ?, condition = ?, amount = ?
                WHERE record_id = ?
                """,
                (item.id, item.name, item.item_type, item.condition, item.amount, record_id),
            )
            if cursor.rowcount == 0:
                return None
        return {
            "record_id": record_id,
            "id": item.id,
            "name": item.name,
            "item_type": item.item_type,
            "condition": item.condition,
            "amount": item.amount,
        }

    def delete_item(self, record_id: int) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM items WHERE record_id = ?", (record_id,))
            return cursor.rowcount > 0
