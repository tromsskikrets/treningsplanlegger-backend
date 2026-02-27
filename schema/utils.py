from typing import List, Optional
from pydantic import BaseModel


class SearchParamaters(BaseModel):
    plaintext: Optional[str] = None
    branch: Optional[List[str]] = None
    environment: Optional[List[str]] = None
    skillevel: Optional[List[str]] = None
    categories: Optional[List[str]] = None
    focusGroup: Optional[List[str]] = None
    disabilities: Optional[List[str]] = None
