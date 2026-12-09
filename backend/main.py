import os
from fastapi import FastAPI, Depends, HTTPException, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from database import engine, Base, SessionLocal
import models, crud, schemas
from transcription import transcribe_ws

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/transcriptions", response_model=schemas.TranscriptionOut)
def add(data: schemas.TranscriptionCreate, db: Session = Depends(get_db)):
    return crud.create(db, data)

@app.get("/transcriptions", response_model=list[schemas.TranscriptionOut])
def list_all(db: Session = Depends(get_db)):
    return crud.get_all(db)

@app.put("/transcriptions/{id}", response_model=schemas.TranscriptionOut)
def edit(id: int, data: schemas.TranscriptionUpdate, db: Session = Depends(get_db)):
    obj = crud.update(db, id, data.text)
    if not obj:
        raise HTTPException(404, "Not found")
    return obj

@app.delete("/transcriptions/{id}")
def remove(id: int, db: Session = Depends(get_db)):
    if not crud.delete(db, id):
        raise HTTPException(404, "Not found")
    return {"deleted": id}

@app.websocket("/ws/transcribe")
async def ws_transcribe(ws: WebSocket):
    await transcribe_ws(ws)

# Must stay LAST: serves index.html and dashboard.html
app.mount(
    "/",
    StaticFiles(directory=os.path.join(os.path.dirname(__file__), "frontend"), html=True),
    name="frontend",
)