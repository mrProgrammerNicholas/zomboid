from dataclasses import dataclass
from typing import Dict


@dataclass
class Item:
    id: int
    name: str
    item_type: str
    condition: str
    amount: int


@dataclass
class ConditionStats:
    total_amount: int
    percentages: Dict[str, float]
