from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel

from schema.misc import Branch, Disability, Environment, Equipment, FocusGroup, Category, SkillLevel


class ActivityGet(BaseModel):
    id: int


class ActivityBase(BaseModel):
    name: str
    description: str
    adaptations: Optional[str] = None
    tips: Optional[str] = None
    videoUrl: Optional[str] = None

class ActivityBody(ActivityBase):
    language_id: int
    name: str
    description: str
    adaptations: Optional[str] = None
    tips: Optional[str] = None

class ActivityCreate(ActivityBase):
    language_id: int

    branches: List[str]
    environments: List[str]
    skill_levels: List[str]
    categories: List[str]
    focus_groups: List[str]
    disabilities: Optional[List[str]] = None
    equipment: Optional[List[str]] = None
    images: Optional[List[dict]] = None

class ActivityMeta(BaseModel):
    id: int
    user_id: int
    last_edited: datetime
    original_language_id: int

    branches: List[Branch]
    environments: List[Environment]
    skill_levels: List[SkillLevel]
    categories: List[Category]
    focus_groups: List[FocusGroup]
    disabilities: List[Disability]
    equipment: List[Equipment]

    class Config:
        from_attributes = True

class Activity(ActivityBase):
    id: int
    user_id: int
    last_edited: datetime
    body_user_id: int

    original_language_id: int

    branches: List[Branch]
    environments: List[Environment]
    skill_levels: List[SkillLevel]
    categories: List[Category]
    focus_groups: List[FocusGroup]
    disabilities: List[Disability]
    equipment: List[Equipment]

    class Config:
        from_attributes = True


class ActivityPage(BaseModel):
    total: int
    activities: List[ActivityMeta]
