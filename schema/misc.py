from pydantic import BaseModel


class Branch(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class Environment(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class SkillLevel(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class Category(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class FocusGroup(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class Disability(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class Equipment(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True

class LanguageBase(BaseModel):
    name: str

class LanguageCreate(LanguageBase):
    pass

class Language(LanguageBase):
    id: int

    class Config:
        from_attributes = True
