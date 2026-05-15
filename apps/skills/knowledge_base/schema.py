from pydantic import BaseModel
from typing import Optional

class KBChatParams(BaseModel):
    kb_id: int
    question: str

class KBChatResult(BaseModel):
    answer: str
    context: Optional[str] = None
    status: str
