"""
🎵 AI-Powered Music Generator API
==================================
A FastAPI application that takes text prompts and generates
music output (WAV, MIDI, and melody text notation).

Author: Music Generator API
Version: 1.0.0
"""

import os
import uuid
from datetime import datetime

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from music_generator import (
    generate_melody,
    melody_to_midi,
    melody_to_wav,
    melody_to_text,
)


# ─── App Configuration ───────────────────────────────────────────────────────

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(STATIC_DIR, exist_ok=True)

app = FastAPI(
    title="🎵 AI Music Generator API",
    description=(
        "Generate music from text prompts using rule-based melody synthesis. "
        "Supports WAV audio, MIDI file, and text notation output."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static & output directories for file serving
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.mount("/outputs", StaticFiles(directory=OUTPUT_DIR), name="outputs")

# Templates for optional frontend UI
templates = Jinja2Templates(directory=TEMPLATES_DIR)


# ─── Request / Response Models ───────────────────────────────────────────────

class MusicRequest(BaseModel):
    """Request body for music generation."""
    prompt: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Text prompt describing the desired music",
        json_schema_extra={"example": "happy birthday tune"},
    )
    num_bars: int = Field(
        default=8,
        ge=2,
        le=32,
        description="Number of bars to generate (2-32)",
    )


class MusicResponse(BaseModel):
    """Response body containing generated music information."""
    result: str = Field(description="Melody text notation")
    prompt: str = Field(description="Original prompt")
    mood: str = Field(description="Detected mood")
    key: str = Field(description="Musical key")
    scale: str = Field(description="Scale used")
    tempo: int = Field(description="Tempo in BPM")
    num_notes: int = Field(description="Number of notes generated")
    wav_url: str = Field(description="URL to download WAV file")
    midi_url: str = Field(description="URL to download MIDI file")
    generated_at: str = Field(description="Timestamp of generation")


# ─── API Endpoints ───────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the frontend UI."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/generate-music", response_model=MusicResponse)
async def generate_music(req: MusicRequest, request: Request):
    """
    Generate music from a text prompt.

    Takes a text prompt describing the desired mood/style of music
    and generates:
    - WAV audio file (downloadable)
    - MIDI file (downloadable)
    - Text notation of the melody

    The music is generated using rule-based melody synthesis with
    mood detection, scale selection, and rhythmic pattern generation.
    """
    # Generate unique ID for this generation
    gen_id = uuid.uuid4().hex[:10]

    # Generate melody from prompt
    melody = generate_melody(req.prompt, num_bars=req.num_bars)

    # Export to files
    wav_filename = f"melody_{gen_id}.wav"
    midi_filename = f"melody_{gen_id}.mid"

    wav_path = os.path.join(OUTPUT_DIR, wav_filename)
    midi_path = os.path.join(OUTPUT_DIR, midi_filename)

    melody_to_wav(melody, wav_path)
    melody_to_midi(melody, midi_path)

    # Generate text notation
    melody_text = melody_to_text(melody)

    # Build download URLs
    base_url = str(request.base_url).rstrip("/")
    wav_url = f"{base_url}/outputs/{wav_filename}"
    midi_url = f"{base_url}/outputs/{midi_filename}"

    return MusicResponse(
        result=melody_text,
        prompt=req.prompt,
        mood=melody.mood.value,
        key=melody.key_name,
        scale=melody.scale_name,
        tempo=melody.tempo,
        num_notes=len(melody.notes),
        wav_url=wav_url,
        midi_url=midi_url,
        generated_at=datetime.utcnow().isoformat() + "Z",
    )


@app.get("/download/{filename}")
async def download_file(filename: str):
    """Download a generated music file."""
    filepath = os.path.join(OUTPUT_DIR, filename)
    if not os.path.exists(filepath):
        return {"error": "File not found"}
    return FileResponse(
        filepath,
        media_type="application/octet-stream",
        filename=filename,
    )


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "AI Music Generator API",
        "version": "1.0.0",
    }


# ─── Run ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
