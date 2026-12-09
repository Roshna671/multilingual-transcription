from pydantic import BaseModel
from datetime import datetime

class TranscriptionCreate(BaseModel):
    text: str
    language: str = "hi-en"

class TranscriptionUpdate(BaseModel):
    text: str

class TranscriptionOut(BaseModel):
    id: int
    text: str
    language: str
    created_at: datetime

    class Config:
        from_attributes = True