# models.py — core domain models (Pydantic)
from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import datetime

TaskType = Literal["one_off", "daily", "weekly", "monthly", "quest_step"]
TaskState = Literal["active", "completed", "snoozed", "failed"]

class Task(BaseModel):
    id: Optional[int] = None
    title: str
    notes: Optional[str] = None
    type: TaskType
    state: TaskState = "active"
    priority: int = 0
    estimate_min: int = 0
    start_at: Optional[datetime] = None
    due_at: Optional[datetime] = None
    recurrence_json: Optional[str] = None
    tags_json: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class Quest(BaseModel):
    id: Optional[int] = None
    title: str
    summary: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class QuestStep(BaseModel):
    id: Optional[int] = None
    quest_id: int
    task_id: int
    order_index: int = 0
    depends_on_ids_json: Optional[str] = None

class Streak(BaseModel):
    id: Optional[int] = None
    kind: Literal["daily","weekly"]  # extend later if needed
    current_count: int = 0
    best_count: int = 0
    updated_at: Optional[datetime] = None

class ProgressLog(BaseModel):
    id: Optional[int] = None
    task_id: int
    action: Literal["add","complete","snooze","fail","override"]
    at: datetime
    delta_xp: int = 0
    delta_coins: int = 0
    meta_json: Optional[str] = None

class Wallet(BaseModel):
    id: int = 1
    coins: int = 0

class StoreItem(BaseModel):
    id: Optional[int] = None
    code: str
    name: str
    cost_coins: int

class Purchase(BaseModel):
    id: Optional[int] = None
    item_code: str
    qty: int
    purchased_at: datetime

class Setting(BaseModel):
    key: str
    value: str
 