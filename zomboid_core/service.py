from collections import defaultdict
import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union
from .models import ConditionStats, Item
from .readers import DataReader, ReaderFactory


class InventoryService:
    def __init__(self, source: Optional[Union[str, Path]] = None, reader: Optional[DataReader] = None):
        self.source = Path(source) if source else None
        if reader:
            self.reader = reader
        elif self.source:
            self.reader = ReaderFactory.get_reader(self.source)
        else:
            self.reader = None

    def _iter_items(self):
        if not self.source or not self.reader:
            raise ValueError("Data source and reader must be configured.")
        return self.reader.read_stream(self.source)

    def get_paginated_items(self, page: int = 1, page_size: int = 20) -> Tuple[List[Item], int, int]:
        if page < 1:
            page = 1
        if page_size < 1:
            page_size = 20

        start = (page - 1) * page_size
        end = start + page_size

        page_items: List[Item] = []
        total_items = 0

        for idx, item in enumerate(self._iter_items()):
            total_items += 1
            if start <= idx < end:
                page_items.append(item)

        total_pages = math.ceil(total_items / page_size) if total_items > 0 else 1
        return page_items, total_items, total_pages

    def get_item_by_id(self, item_id: int) -> List[Item]:
        return [item for item in self._iter_items() if item.id == item_id]

    def search_items_by_name(self, query: str) -> List[Item]:
        normalized = query.strip().lower()
        return [item for item in self._iter_items() if normalized in item.name.lower()]

    def calculate_condition_percentages(self, items: List[Item]) -> ConditionStats:
        totals_by_condition: Dict[str, int] = defaultdict(int)
        total_amount = 0

        for item in items:
            totals_by_condition[item.condition] += item.amount
            total_amount += item.amount

        if total_amount == 0:
            return ConditionStats(total_amount=0, percentages={})

        percentages = {
            cond: round((amount / total_amount) * 100, 2)
            for cond, amount in totals_by_condition.items()
        }
        return ConditionStats(total_amount=total_amount, percentages=percentages)

    def get_all_condition_percentages(self) -> ConditionStats:
        return self.calculate_condition_percentages(list(self._iter_items()))

    def get_item_condition_percentages(self, name: str) -> ConditionStats:
        normalized = name.strip().lower()
        matched = [item for item in self._iter_items() if item.name.lower() == normalized]
        return self.calculate_condition_percentages(matched)
