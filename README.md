# 🎵 AI-Powered Music Generator API

A FastAPI application that generates music from text prompts using rule-based melody synthesis. Describe a mood, scene, or feeling — and the API composes a unique melody for you, delivered as **WAV audio**, **MIDI file**, and **text notation**.

![Python](https://img.shields.io/badge/Python-3.9+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## ✨ Features

- **Text-to-Music Generation** — Describe your desired music in plain English
- **Mood Detection** — Automatically detects mood (happy, sad, epic, calm, etc.)
- **Multiple Output Formats** — WAV audio, MIDI file, and text notation
- **Deterministic Output** — Same prompt always generates the same melody
- **Beautiful Frontend UI** — Bonus interactive web interface
- **Downloadable Files** — Direct download links for generated music
- **Swagger API Docs** — Auto-generated at `/docs`

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/music-generator-api.git
   cd music-generator-api
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the server:**
   ```bash
   python main.py
   ```

5. **Open in browser:**
   - Frontend UI: [http://localhost:8000](http://localhost:8000)
   - API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 📌 API Usage

### Endpoint: `POST /generate-music`

Generate music from a text prompt.

#### Request Body

```json
{
  "prompt": "happy birthday tune",
  "num_bars": 8
}
```

| Field      | Type   | Required | Default | Description                    |
|------------|--------|----------|---------|--------------------------------|
| `prompt`   | string | ✅       | —       | Text describing desired music  |
| `num_bars` | int    | ❌       | 8       | Number of bars (2-32)          |

#### Response

```json
{
  "result": "🎵 Melody in E Major\n   Mood: Happy | Tempo: 130 BPM\n   Notes: 42\n\n   Notation:\n   Bar  1: E5♩ F#5♩ E5♪ D5♪ ...",
  "prompt": "happy birthday tune",
  "mood": "happy",
  "key": "E",
  "scale": "Major",
  "tempo": 130,
  "num_notes": 42,
  "wav_url": "http://localhost:8000/outputs/melody_abc123.wav",
  "midi_url": "http://localhost:8000/outputs/melody_abc123.mid",
  "generated_at": "2026-04-14T16:00:00Z"
}
```

---

### Example: Using cURL

```bash
curl -X POST http://localhost:8000/generate-music \
  -H "Content-Type: application/json" \
  -d '{"prompt": "happy birthday tune"}'
```

### Example: Using Python

```python
import requests

response = requests.post(
    "http://localhost:8000/generate-music",
    json={"prompt": "calm relaxing meditation", "num_bars": 16}
)

data = response.json()
print(f"Mood: {data['mood']}")
print(f"Key: {data['key']} {data['scale']}")
print(f"WAV: {data['wav_url']}")
print(data['result'])
```

---

## 🧠 How It Works

### Music Generation Pipeline

```
Text Prompt → Mood Detection → Scale & Key Selection → Melody Generation → Audio Synthesis
```

1. **Mood Detection** — Keywords in the prompt are matched against mood categories (happy, sad, epic, calm, mysterious, romantic, energetic, playful)

2. **Scale Selection** — Each mood maps to a musical scale:
   - Happy → Major Scale
   - Sad → Natural Minor
   - Epic → Harmonic Minor
   - Calm → Major Pentatonic
   - Mysterious → Phrygian Dominant

3. **Melody Generation** — Notes are generated using:
   - Preferential stepwise motion (realistic melodic movement)
   - Mood-based rhythmic patterns
   - Dynamic velocity variation for expression
   - Occasional rests for natural phrasing

4. **Audio Synthesis** — WAV files are created using:
   - Sine wave synthesis with harmonics
   - ADSR envelope shaping
   - 16-bit, 44.1kHz output

---

## 📁 Project Structure

```
music-generator-api/
├── main.py              # FastAPI application & endpoints
├── music_generator.py   # Core music generation logic
├── requirements.txt     # Python dependencies
├── README.md            # This file
├── templates/
│   └── index.html       # Frontend UI (bonus)
├── static/              # Static assets
└── outputs/             # Generated music files (auto-created)
```

---

## 🎵 Supported Moods

| Mood        | Scale              | Tempo  | Example Prompt             |
|-------------|-------------------|--------|----------------------------|
| 🎉 Happy    | Major              | 130 BPM | "happy birthday tune"     |
| 😢 Sad      | Natural Minor      | 72 BPM  | "sad melancholy piano"    |
| ⚡ Energetic | Major              | 150 BPM | "energetic dance beat"    |
| 🧘 Calm     | Major Pentatonic   | 68 BPM  | "calm relaxing meditation"|
| ⚔️ Epic     | Harmonic Minor     | 100 BPM | "epic cinematic battle"   |
| 💕 Romantic | Major              | 80 BPM  | "romantic love serenade"  |
| 🌙 Mysterious | Phrygian Dominant | 85 BPM | "mysterious dark suspense"|
| 🎪 Playful  | Pentatonic         | 140 BPM | "playful cartoon quirky"  |

---

## 🩺 Other Endpoints

| Method | Endpoint                | Description                    |
|--------|------------------------|--------------------------------|
| GET    | `/`                    | Frontend UI                    |
| GET    | `/docs`                | Swagger API documentation      |
| GET    | `/redoc`               | ReDoc API documentation        |
| GET    | `/health`              | Health check                   |
| GET    | `/download/{filename}` | Download a generated file      |

---

## 📄 License

MIT License — Feel free to use, modify, and distribute.
