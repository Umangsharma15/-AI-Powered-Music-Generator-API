"""
Music Generator Module
======================
Rule-based melody generator with WAV and MIDI synthesis.
Maps text prompts to musical moods, scales, and rhythmic patterns
to produce unique melodies.
"""

import hashlib
import os
import struct
import wave
import random
import math
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Tuple

import numpy as np
from midiutil import MIDIFile


# ─── Musical Constants ───────────────────────────────────────────────────────

class Mood(Enum):
    HAPPY = "happy"
    SAD = "sad"
    ENERGETIC = "energetic"
    CALM = "calm"
    EPIC = "epic"
    ROMANTIC = "romantic"
    MYSTERIOUS = "mysterious"
    PLAYFUL = "playful"


# Scales defined as semitone intervals from root
SCALES = {
    Mood.HAPPY:       [0, 2, 4, 5, 7, 9, 11],       # Major scale
    Mood.SAD:         [0, 2, 3, 5, 7, 8, 10],        # Natural minor
    Mood.ENERGETIC:   [0, 2, 4, 5, 7, 9, 11],        # Major scale (faster tempo)
    Mood.CALM:        [0, 2, 4, 7, 9],                # Major pentatonic
    Mood.EPIC:        [0, 2, 3, 5, 7, 8, 11],        # Harmonic minor
    Mood.ROMANTIC:    [0, 2, 4, 5, 7, 9, 11],        # Major scale
    Mood.MYSTERIOUS:  [0, 1, 4, 5, 7, 8, 11],        # Phrygian dominant
    Mood.PLAYFUL:     [0, 2, 4, 7, 9],               # Pentatonic
}

MOOD_TEMPOS = {
    Mood.HAPPY:       130,
    Mood.SAD:         72,
    Mood.ENERGETIC:   150,
    Mood.CALM:        68,
    Mood.EPIC:        100,
    Mood.ROMANTIC:    80,
    Mood.MYSTERIOUS:  85,
    Mood.PLAYFUL:     140,
}

MOOD_OCTAVES = {
    Mood.HAPPY:       5,
    Mood.SAD:         4,
    Mood.ENERGETIC:   5,
    Mood.CALM:        4,
    Mood.EPIC:        4,
    Mood.ROMANTIC:    4,
    Mood.MYSTERIOUS:  3,
    Mood.PLAYFUL:     5,
}

# Keywords for mood detection
MOOD_KEYWORDS = {
    Mood.HAPPY:       ["happy", "joy", "cheerful", "bright", "birthday", "celebrate", "party", "fun", "smile", "laugh", "excited", "wonderful", "great"],
    Mood.SAD:         ["sad", "melancholy", "sorrow", "cry", "tear", "lonely", "heartbreak", "grief", "mourn", "blue", "gloomy", "depressed"],
    Mood.ENERGETIC:   ["energetic", "fast", "dance", "rock", "power", "pump", "edm", "electronic", "beat", "intense", "fire", "hype", "upbeat"],
    Mood.CALM:        ["calm", "relax", "peaceful", "zen", "meditation", "sleep", "gentle", "soft", "quiet", "ambient", "soothing", "chill", "lullaby"],
    Mood.EPIC:        ["epic", "cinematic", "battle", "war", "heroic", "grand", "dramatic", "orchestra", "film", "trailer", "powerful", "majestic"],
    Mood.ROMANTIC:    ["romantic", "love", "heart", "valentine", "kiss", "wedding", "sweet", "tender", "passion", "serenade", "affection"],
    Mood.MYSTERIOUS:  ["mysterious", "dark", "suspense", "eerie", "creepy", "horror", "haunted", "shadow", "enigma", "thriller", "fog", "night"],
    Mood.PLAYFUL:     ["playful", "bouncy", "quirky", "silly", "cartoon", "whimsical", "childish", "funny", "game", "circus", "toy"],
}


@dataclass
class Note:
    """Represents a single musical note."""
    pitch: int          # MIDI pitch (0-127)
    duration: float     # Duration in beats
    velocity: int = 100 # Note velocity (volume)


@dataclass
class Melody:
    """Represents a generated melody."""
    notes: List[Note]
    tempo: int
    mood: Mood
    key_name: str
    scale_name: str


# ─── Mood Detection ──────────────────────────────────────────────────────────

def detect_mood(prompt: str) -> Mood:
    """Detect the musical mood from a text prompt using keyword matching."""
    prompt_lower = prompt.lower()
    scores = {}

    for mood, keywords in MOOD_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in prompt_lower)
        # Boost score for exact word matches
        words = prompt_lower.split()
        score += sum(2 for kw in keywords if kw in words)
        scores[mood] = score

    best_mood = max(scores, key=scores.get)

    # If no keywords matched, use the prompt hash to deterministically pick a mood
    if scores[best_mood] == 0:
        hash_val = int(hashlib.md5(prompt.encode()).hexdigest(), 16)
        moods = list(Mood)
        best_mood = moods[hash_val % len(moods)]

    return best_mood


# ─── Note/Key Helpers ─────────────────────────────────────────────────────────

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

def midi_note(note_name: str, octave: int) -> int:
    """Convert note name + octave to MIDI note number."""
    return NOTE_NAMES.index(note_name) + (octave + 1) * 12

def get_scale_notes(root: int, scale: List[int], octave_range: int = 2) -> List[int]:
    """Generate a list of MIDI notes for a given scale across octave range."""
    notes = []
    for octave_offset in range(octave_range):
        for interval in scale:
            note = root + interval + (octave_offset * 12)
            if 0 <= note <= 127:
                notes.append(note)
    return notes


# ─── Melody Generation ───────────────────────────────────────────────────────

def generate_melody(prompt: str, num_bars: int = 8) -> Melody:
    """
    Generate a melody from a text prompt.
    
    Uses the prompt to determine mood, scale, tempo, and then
    creates a pseudo-random (but deterministic per prompt) melody.
    """
    # Seed RNG from prompt for deterministic output
    seed = int(hashlib.md5(prompt.encode()).hexdigest(), 16) % (2**32)
    rng = random.Random(seed)

    mood = detect_mood(prompt)
    scale = SCALES[mood]
    tempo = MOOD_TEMPOS[mood]
    base_octave = MOOD_OCTAVES[mood]

    # Determine key from prompt hash
    key_index = seed % 12
    root_note = key_index + (base_octave * 12) + 12  # MIDI note
    key_name = NOTE_NAMES[key_index]

    scale_notes = get_scale_notes(root_note, scale, octave_range=2)

    # Define rhythmic patterns based on mood
    if mood in (Mood.ENERGETIC, Mood.PLAYFUL):
        duration_choices = [0.25, 0.25, 0.5, 0.5, 0.5, 1.0]
    elif mood in (Mood.CALM, Mood.SAD, Mood.ROMANTIC):
        duration_choices = [0.5, 1.0, 1.0, 1.5, 2.0]
    elif mood == Mood.EPIC:
        duration_choices = [0.5, 1.0, 1.0, 2.0, 2.0]
    else:
        duration_choices = [0.25, 0.5, 0.5, 1.0, 1.0]

    # Generate melody notes
    notes = []
    total_beats = num_bars * 4  # 4/4 time
    current_beat = 0.0
    prev_note_idx = len(scale_notes) // 2  # Start from middle of scale

    while current_beat < total_beats:
        # Melodic movement: prefer stepwise motion with occasional leaps
        movement = rng.choices(
            [-3, -2, -1, 0, 1, 2, 3],
            weights=[1, 3, 5, 2, 5, 3, 1],
            k=1
        )[0]
        note_idx = max(0, min(len(scale_notes) - 1, prev_note_idx + movement))
        pitch = scale_notes[note_idx]

        duration = rng.choice(duration_choices)

        # Don't exceed total beats
        if current_beat + duration > total_beats:
            duration = total_beats - current_beat

        # Vary velocity for expression
        if mood == Mood.CALM:
            velocity = rng.randint(50, 80)
        elif mood == Mood.EPIC:
            velocity = rng.randint(80, 120)
        elif mood == Mood.ENERGETIC:
            velocity = rng.randint(85, 110)
        else:
            velocity = rng.randint(65, 100)

        # Occasional rest
        if rng.random() < 0.1:
            velocity = 0

        notes.append(Note(pitch=pitch, duration=duration, velocity=velocity))
        current_beat += duration
        prev_note_idx = note_idx

    scale_name = {
        Mood.HAPPY: "Major",
        Mood.SAD: "Natural Minor",
        Mood.ENERGETIC: "Major",
        Mood.CALM: "Major Pentatonic",
        Mood.EPIC: "Harmonic Minor",
        Mood.ROMANTIC: "Major",
        Mood.MYSTERIOUS: "Phrygian Dominant",
        Mood.PLAYFUL: "Pentatonic",
    }[mood]

    return Melody(
        notes=notes,
        tempo=tempo,
        mood=mood,
        key_name=key_name,
        scale_name=scale_name,
    )


# ─── MIDI Export ──────────────────────────────────────────────────────────────

def melody_to_midi(melody: Melody, filepath: str) -> str:
    """Export a Melody to a MIDI file."""
    midi = MIDIFile(1)  # One track
    track = 0
    channel = 0
    time = 0.0

    midi.addTempo(track, 0, melody.tempo)
    midi.addProgramChange(track, channel, 0, 0)  # Acoustic Grand Piano

    for note in melody.notes:
        if note.velocity > 0:
            midi.addNote(track, channel, note.pitch, time, note.duration, note.velocity)
        time += note.duration

    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "wb") as f:
        midi.writeFile(f)

    return filepath


# ─── WAV Synthesis ────────────────────────────────────────────────────────────

def midi_to_freq(midi_note: int) -> float:
    """Convert MIDI note number to frequency in Hz."""
    return 440.0 * (2 ** ((midi_note - 69) / 12.0))


def generate_tone(freq: float, duration: float, sample_rate: int = 44100,
                  amplitude: float = 0.5) -> np.ndarray:
    """Generate a sine wave tone with ADSR envelope (NumPy vectorized)."""
    num_samples = int(sample_rate * duration)
    if num_samples == 0:
        return np.array([], dtype=np.float64)

    # ADSR envelope parameters
    attack = min(0.02, duration * 0.1)
    decay = min(0.05, duration * 0.15)
    sustain_level = 0.7
    release = min(0.05, duration * 0.2)

    attack_samples = int(attack * sample_rate)
    decay_samples = int(decay * sample_rate)
    release_samples = int(release * sample_rate)
    sustain_samples = max(0, num_samples - attack_samples - decay_samples - release_samples)

    # Build ADSR envelope as numpy array
    envelope_parts = []
    if attack_samples > 0:
        envelope_parts.append(np.linspace(0.0, 1.0, attack_samples, endpoint=False))
    if decay_samples > 0:
        envelope_parts.append(np.linspace(1.0, sustain_level, decay_samples, endpoint=False))
    if sustain_samples > 0:
        envelope_parts.append(np.full(sustain_samples, sustain_level))
    if release_samples > 0:
        envelope_parts.append(np.linspace(sustain_level, 0.0, release_samples))

    if envelope_parts:
        envelope = np.concatenate(envelope_parts)
    else:
        envelope = np.ones(num_samples)
    # Trim/pad to exact length
    envelope = envelope[:num_samples]
    if len(envelope) < num_samples:
        envelope = np.pad(envelope, (0, num_samples - len(envelope)))

    # Time array
    t = np.arange(num_samples, dtype=np.float64) / sample_rate
    two_pi_f = 2.0 * np.pi * freq

    # Sine wave with harmonics for richer sound
    wave_data = (
        np.sin(two_pi_f * t) * 0.6 +
        np.sin(two_pi_f * 2 * t) * 0.2 +
        np.sin(two_pi_f * 3 * t) * 0.1 +
        np.sin(two_pi_f * 4 * t) * 0.05
    )

    return wave_data * envelope * amplitude


def melody_to_wav(melody: Melody, filepath: str) -> str:
    """Synthesize a Melody to a WAV audio file (NumPy vectorized)."""
    sample_rate = 44100
    chunks = []

    beat_duration = 60.0 / melody.tempo  # Duration of one beat in seconds

    for note in melody.notes:
        duration_seconds = note.duration * beat_duration

        if note.velocity == 0:
            # Rest
            num_silence = int(sample_rate * duration_seconds)
            chunks.append(np.zeros(num_silence, dtype=np.float64))
        else:
            freq = midi_to_freq(note.pitch)
            amplitude = (note.velocity / 127.0) * 0.5
            tone = generate_tone(freq, duration_seconds, sample_rate, amplitude)
            chunks.append(tone)

    # Concatenate all chunks
    if chunks:
        all_samples = np.concatenate(chunks)
    else:
        all_samples = np.array([], dtype=np.float64)

    # Normalize
    if len(all_samples) > 0:
        peak = np.max(np.abs(all_samples))
        if peak > 0:
            all_samples = all_samples / peak * 0.9

    # Convert to 16-bit integers
    pcm_data = (all_samples * 32767).astype(np.int16)

    # Write WAV
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with wave.open(filepath, "w") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)  # 16-bit
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(pcm_data.tobytes())

    return filepath


# ─── Melody Text Representation ──────────────────────────────────────────────

def melody_to_text(melody: Melody) -> str:
    """Convert melody to human-readable text notation."""
    lines = []
    lines.append(f"🎵 Melody in {melody.key_name} {melody.scale_name}")
    lines.append(f"   Mood: {melody.mood.value.title()} | Tempo: {melody.tempo} BPM")
    lines.append(f"   Notes: {len(melody.notes)}")
    lines.append("")
    lines.append("   Notation:")

    bar_beats = 0
    bar_num = 1
    bar_notes = []

    for note in melody.notes:
        if note.velocity == 0:
            note_str = "rest"
        else:
            note_idx = note.pitch % 12
            octave = (note.pitch // 12) - 1
            note_str = f"{NOTE_NAMES[note_idx]}{octave}"

        # Duration symbol
        if note.duration >= 2.0:
            dur_sym = "𝅝"  # whole-ish
        elif note.duration >= 1.0:
            dur_sym = "𝅗𝅥"  # half
        elif note.duration >= 0.5:
            dur_sym = "♩"  # quarter
        else:
            dur_sym = "♪"  # eighth

        bar_notes.append(f"{note_str}{dur_sym}")
        bar_beats += note.duration

        if bar_beats >= 4.0:
            lines.append(f"   Bar {bar_num:2d}: {' '.join(bar_notes)}")
            bar_notes = []
            bar_beats = 0
            bar_num += 1

    if bar_notes:
        lines.append(f"   Bar {bar_num:2d}: {' '.join(bar_notes)}")

    return "\n".join(lines)
