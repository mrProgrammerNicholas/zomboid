from contextlib import asynccontextmanager
import math
from pathlib import Path
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from zomboid_core import InventoryService, Item, ReaderFactory, SQLiteItemRepository


class ItemCreate(BaseModel):
    id: int = Field(..., ge=1)
    name: str = Field(..., min_length=1)
    item_type: str = Field(..., min_length=1)
    condition: str = Field(..., min_length=1)
    amount: int = Field(..., ge=0)


class ItemRecordResponse(BaseModel):
    record_id: int
    id: int
    name: str
    item_type: str
    condition: str
    amount: int


class ItemResponse(BaseModel):
    id: int
    name: str
    item_type: str
    condition: str
    amount: int


class PaginatedItemsResponse(BaseModel):
    items: List[ItemRecordResponse]
    page: int
    page_size: int
    total_items: int
    total_pages: int


class StatsResponse(BaseModel):
    scope: str
    total_amount: int
    percentages: Dict[str, float]


repo = SQLiteItemRepository("zomboid.db")
analytics_service = InventoryService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    csv_path = Path("data/items.csv")
    if csv_path.exists():
        reader = ReaderFactory.get_reader(csv_path)
        repo.seed_from_items(reader.read_all(csv_path))
    yield


app = FastAPI(title="Zomboid Accounting System API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/items", response_model=PaginatedItemsResponse)
def list_items(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=500),
):
    records, total_items = repo.get_paginated_with_record_ids(page=page, page_size=page_size)
    total_pages = math.ceil(total_items / page_size) if total_items > 0 else 1
    return PaginatedItemsResponse(
        items=[ItemRecordResponse(**r) for r in records],
        page=page,
        page_size=page_size,
        total_items=total_items,
        total_pages=total_pages,
    )


@app.get("/api/items/search", response_model=List[ItemResponse])
def search_items(name: str = Query(..., min_length=1)):
    items = repo.search_by_name(name)
    return [
        ItemResponse(
            id=i.id,
            name=i.name,
            item_type=i.item_type,
            condition=i.condition,
            amount=i.amount,
        )
        for i in items
    ]


@app.get("/api/items/{item_id}", response_model=List[ItemResponse])
def get_item_by_id(item_id: int):
    items = repo.get_by_id(item_id)
    if not items:
        raise HTTPException(status_code=404, detail="Item not found")
    return [
        ItemResponse(
            id=i.id,
            name=i.name,
            item_type=i.item_type,
            condition=i.condition,
            amount=i.amount,
        )
        for i in items
    ]


@app.get("/api/stats", response_model=StatsResponse)
def get_stats(name: Optional[str] = Query(None)):
    all_items = repo.get_all()
    if name:
        normalized = name.strip().lower()
        filtered = [i for i in all_items if i.name.lower() == normalized]
        stats = analytics_service.calculate_condition_percentages(filtered)
        scope = name
    else:
        stats = analytics_service.calculate_condition_percentages(all_items)
        scope = "All Items"
    return StatsResponse(
        scope=scope,
        total_amount=stats.total_amount,
        percentages=stats.percentages,
    )


@app.post("/api/items", response_model=ItemRecordResponse, status_code=201)
def create_item(payload: ItemCreate):
    created = repo.create_item(
        Item(
            id=payload.id,
            name=payload.name,
            item_type=payload.item_type,
            condition=payload.condition,
            amount=payload.amount,
        )
    )
    return ItemRecordResponse(**created)


@app.put("/api/items/{record_id}", response_model=ItemRecordResponse)
def update_item(record_id: int, payload: ItemCreate):
    updated = repo.update_item(
        record_id,
        Item(
            id=payload.id,
            name=payload.name,
            item_type=payload.item_type,
            condition=payload.condition,
            amount=payload.amount,
        ),
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Record not found")
    return ItemRecordResponse(**updated)


@app.delete("/api/items/{record_id}", status_code=204)
def delete_item(record_id: int):
    deleted = repo.delete_item(record_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Record not found")
    return None
