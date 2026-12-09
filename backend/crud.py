from sqlalchemy.orm import Session
import models, schemas

def create(db: Session, data: schemas.TranscriptionCreate):
    obj = models.Transcription(**data.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

def get_all(db: Session):
    return db.query(models.Transcription).order_by(models.Transcription.id.desc()).all()

def get_one(db: Session, id: int):
    return db.query(models.Transcription).filter_by(id=id).first()

def update(db: Session, id: int, text: str):
    obj = get_one(db, id)
    if obj:
        obj.text = text
        db.commit(); db.refresh(obj)
    return obj

def delete(db: Session, id: int):
    obj = get_one(db, id)
    if obj:
        db.delete(obj); db.commit()
    return obj