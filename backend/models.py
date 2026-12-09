from sqlalchemy import Column, Integer, Text, String, DateTime
from sqlalchemy.sql import func
from database import Base

class Transcription(Base):
    __tablename__ = "transcriptions"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(Text, nullable=False)
    language = Column(String(50), default="hi-en")
    created_at = Column(DateTime(timezone=True), server_default=func.now())