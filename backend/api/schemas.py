from pydantic import BaseModel
from typing import Any


class AssessRequest(BaseModel):
    company: str
    compare: bool = False


class SSEEvent(BaseModel):
    type: str
    data: Any = None
