import asyncio, os, traceback
from fastapi import WebSocket, WebSocketDisconnect
from google import genai
from google.genai import types
from database import SessionLocal  # loads .env first
import crud, schemas

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options={"api_version": "v1beta"},
)
MODEL = "gemini-3.5-transcribe-live"
CONFIG = types.LiveConnectConfig(
    response_modalities=["TEXT"],
    input_audio_transcription=types.AudioTranscriptionConfig(
        language_codes=[]  # auto-detect Hindi/English
    ),
)

async def transcribe_ws(ws: WebSocket):
    await ws.accept()
    print("Browser connected")
    try:
        async with client.aio.live.connect(model=MODEL, config=CONFIG) as session:
            print("Gemini session open")

            async def from_browser():
                try:
                    while True:
                        data = await ws.receive_bytes()
                        await session.send_realtime_input(
                            audio=types.Blob(data=data, mime_type="audio/pcm;rate=16000")
                        )
                except WebSocketDisconnect:
                    print("Browser disconnected")
                except Exception:
                    traceback.print_exc()

            async def to_browser():
                try:
                    while True:  # receive() ends after each turn, so loop
                        async for resp in session.receive():
                            sc = resp.server_content
                            if not sc:
                                continue
                            if sc.interim_input_transcription:
                                await ws.send_json({
                                    "type": "interim",
                                    "text": sc.interim_input_transcription.text,
                                })
                            if sc.input_transcription:
                                text = sc.input_transcription.text
                                print("FINAL:", text)
                                db = SessionLocal()
                                try:
                                    crud.create(db, schemas.TranscriptionCreate(text=text))
                                finally:
                                    db.close()
                                await ws.send_json({"type": "final", "text": text})
                        await asyncio.sleep(0.01)
                except Exception:
                    traceback.print_exc()

            tasks = [asyncio.create_task(from_browser()),
                     asyncio.create_task(to_browser())]
            await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            for t in tasks:
                t.cancel()
    except Exception:
        traceback.print_exc()
    print("Session ended")