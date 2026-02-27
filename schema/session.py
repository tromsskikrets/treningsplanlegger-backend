
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel
from .misc import Branch, Category

from schema.activity import Activity, ActivityGet


class SectionBase(BaseModel):
    title: str


class SessionLanguage(BaseModel):
    language_id: int
    
    title: str
    description: str | None = None


class Section(SectionBase):
    id: int
    activities: List[Activity] = []

    class Config:
        from_attributes = True


class SessionBase(BaseModel):
    title: str | None = None
    description: str | None = None
    branches: List[str]
    categories: List[str]
    sections: int


class SessionCreate(SessionBase):
    title: str
    description: str
    section_titles: List[str]
    selected_activities: List[List[ActivityGet]]

class SectionCreate(BaseModel):
    idx: int
    title: str
    description: str | None = None
    selected_activities: List[ActivityGet]

class SessionUpdate(BaseModel):
    branches: List[str]
    categories: List[str]

class SessionMeta(BaseModel):
    id: int
    last_edited: datetime
    branches: List[Branch] = []
    categories: List[Category] = []
    original_language_id: int
    user_id: int

    class Config:
        from_attributes = True

class Session(SessionBase):
    id: int
    branches: List[Branch] = []
    categories: List[Category] = []
    sections: List[Section] = []
    original_language_id: int
    last_edited: datetime
    user_id: int

    class Config:
        from_attributes = True


class SessionPage(BaseModel):
    total: int
    sessions: List[SessionMeta]
