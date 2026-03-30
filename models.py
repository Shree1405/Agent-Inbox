from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Literal


class Email(BaseModel):
    id: int
    sender: str
    subject: str
    body: str
    category: Optional[Literal["bug", "feature", "fyi", "spam", "meeting"]] = None
    priority: Optional[int] = None  # 1=highest, 3=lowest
    status: Literal["unread", "triaged", "archived"] = "unread"


class Task(BaseModel):
    id: int
    email_id: Optional[int] = None
    description: str
    deadline: int  # step number by which task must be completed
    priority: int = 2
    status: Literal["pending", "completed"] = "pending"


class Resources(BaseModel):
    time_remaining: int
    budget_remaining: float


class Observation(BaseModel):
    inbox: List[Email]
    tasks: List[Task]
    resources: Resources
    messages: List[str]
    step_count: int


class Action(BaseModel):
    action_type: Literal["triage_email", "extract_task", "archive_email", "execute_task", "delay_task"]
    item_id: Optional[int] = Field(None, description="The ID of the email or task to act upon")
    
    # Triage payload
    category: Optional[Literal["bug", "feature", "fyi", "spam", "meeting"]] = None
    priority: Optional[int] = None
    
    # Extraction payload
    description: Optional[str] = None
    deadline: Optional[int] = None

    def is_valid(self) -> bool:
        return self.action_type in {"triage_email", "extract_task", "archive_email", "execute_task", "delay_task"}


class StepResult(BaseModel):
    observation: Observation
    reward: float
    done: bool
    info: Dict[str, Any]


class ResetResult(BaseModel):
    observation: Observation


class StateResult(BaseModel):
    state: Dict[str, Any]
