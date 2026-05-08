"""
MIDI Generator & Database Seeder
Creates sample MIDI files for well-known melodies and optionally seeds PostgreSQL.
"""

import os
import sys
import mido
import numpy as np
from mido import MidiFile, MidiTrack, Message

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ai-service"))


# ─── Well-Known Melodies (MIDI note sequences) ──────────────────
# MIDI note numbers: C4=60, D4=62, E4=64, F4=65, G4=67, A4=69, B4=71, C5=72

MELODIES = {
    "happy_birthday": {
        "name": "Happy Birthday",
        "artist": "Traditional",
        "notes": [
            60, 60, 62, 60, 65, 64,
            60, 60, 62, 60, 67, 65,
            60, 60, 72, 69, 65, 64, 62,
            70, 70, 69, 65, 67, 65,
        ],
    },
    "twinkle_twinkle": {
        "name": "Twinkle Twinkle Little Star",
        "artist": "Traditional",
        "notes": [
            60, 60, 67, 67, 69, 69, 67,
            65, 65, 64, 64, 62, 62, 60,
            67, 67, 65, 65, 64, 64, 62,
            67, 67, 65, 65, 64, 64, 62,
            60, 60, 67, 67, 69, 69, 67,
            65, 65, 64, 64, 62, 62, 60,
        ],
    },
    "jingle_bells": {
        "name": "Jingle Bells",
        "artist": "James Lord Pierpont",
        "notes": [
            64, 64, 64, 64, 64, 64,
            64, 67, 60, 62, 64,
            65, 65, 65, 65, 65, 64, 64,
            64, 64, 67, 67, 65, 62, 60,
        ],
    },
    "mary_had_a_little_lamb": {
        "name": "Mary Had A Little Lamb",
        "artist": "Traditional",
        "notes": [
            64, 62, 60, 62, 64, 64, 64,
            62, 62, 62,
            64, 67, 67,
            64, 62, 60, 62, 64, 64, 64, 64,
            62, 62, 64, 62, 60,
        ],
    },
    "ode_to_joy": {
        "name": "Ode to Joy",
        "artist": "Ludwig van Beethoven",
        "notes": [
            64, 64, 65, 67, 67, 65, 64, 62,
            60, 60, 62, 64, 64, 62, 62,
            64, 64, 65, 67, 67, 65, 64, 62,
            60, 60, 62, 64, 62, 60, 60,
        ],
    },
    "frere_jacques": {
        "name": "Frere Jacques (Are You Sleeping)",
        "artist": "Traditional",
        "notes": [
            60, 62, 64, 60, 60, 62, 64, 60,
            64, 65, 67, 64, 65, 67,
            67, 69, 67, 65, 64, 60,
            67, 69, 67, 65, 64, 60,
            60, 55, 60, 60, 55, 60,
        ],
    },
    "london_bridge": {
        "name": "London Bridge Is Falling Down",
        "artist": "Traditional",
        "notes": [
            67, 69, 67, 65, 64, 65, 67,
            62, 64, 65, 64, 65, 67,
            67, 69, 67, 65, 64, 65, 67,
            62, 67, 64, 60,
        ],
    },
    "do_re_mi": {
        "name": "Do Re Mi",
        "artist": "Rodgers & Hammerstein",
        "notes": [
            60, 62, 64, 60, 64, 60, 64,
            62, 64, 65, 65, 64, 62, 65,
            64, 65, 67, 64, 67, 64, 67,
            65, 67, 69, 69, 67, 65, 69,
        ],
    },
    "amazing_grace": {
        "name": "Amazing Grace",
        "artist": "John Newton",
        "notes": [
            60, 64, 64, 67, 64, 67, 69,
            67, 64, 64, 62, 60,
            60, 64, 64, 67, 64, 67,
            69, 72,
        ],
    },
    "auld_lang_syne": {
        "name": "Auld Lang Syne",
        "artist": "Robert Burns",
        "notes": [
            60, 64, 64, 64, 67,
            65, 64, 65, 67, 64,
            64, 67, 69, 72, 72,
            69, 67, 69, 72, 69,
            67, 64, 64, 62, 60,
        ],
    },
    "yankee_doodle": {
        "name": "Yankee Doodle",
        "artist": "Traditional",
        "notes": [
            67, 67, 69, 71, 67, 71, 69,
            67, 67, 69, 71, 67,
            67, 67, 69, 71, 72, 71, 69, 67,
            65, 66, 67, 67,
        ],
    },
    "silent_night": {
        "name": "Silent Night",
        "artist": "Franz Xaver Gruber",
        "notes": [
            67, 69, 67, 64, 67, 69, 67, 64,
            74, 74, 71, 72, 72, 67,
            69, 69, 71, 69, 67, 69, 67, 64,
            69, 69, 71, 69, 67, 69, 67, 64,
        ],
    },
    "when_the_saints": {
        "name": "When The Saints Go Marching In",
        "artist": "Traditional",
        "notes": [
            60, 64, 65, 67,
            60, 64, 65, 67,
            60, 64, 65, 67, 64, 60, 64, 62,
            64, 64, 62, 60, 60, 64, 67, 67, 65,
        ],
    },
    "row_row_row": {
        "name": "Row Row Row Your Boat",
        "artist": "Traditional",
        "notes": [
            60, 60, 60, 62, 64,
            64, 62, 64, 65, 67,
            72, 72, 72, 67, 67, 67,
            64, 64, 64, 60, 60, 60,
            67, 65, 64, 62, 60,
        ],
    },
    "old_macdonald": {
        "name": "Old MacDonald Had A Farm",
        "artist": "Traditional",
        "notes": [
            67, 67, 67, 64, 65, 65, 64,
            62, 62, 60, 60, 62, 62, 60,
            67, 67, 67, 64, 65, 65, 64,
            62, 62, 60,
        ],
    },
}


def create_midi_file(notes: list[int], output_path: str, tempo: int = 500000):
    """
    Create a MIDI file from a sequence of note numbers.

    Args:
        notes: List of MIDI note numbers (0-127)
        output_path: Path to save the MIDI file
        tempo: Microseconds per beat (default 500000 = 120 BPM)
    """
    mid = MidiFile()
    track = MidiTrack()
    mid.tracks.append(track)

    # Set tempo
    track.append(mido.MetaMessage("set_tempo", tempo=tempo))

    # Add notes
    ticks_per_note = 480  # duration of each note in ticks

    for note in notes:
        track.append(Message("note_on", note=note, velocity=80, time=0))
        track.append(Message("note_off", note=note, velocity=0, time=ticks_per_note))

    mid.save(output_path)


def generate_all_midi_files(output_dir: str = None):
    """Generate MIDI files for all melodies."""
    if output_dir is None:
        output_dir = os.path.join(
            os.path.dirname(__file__), "..", "ai-service", "data", "midi"
        )

    os.makedirs(output_dir, exist_ok=True)

    for song_id, song_data in MELODIES.items():
        output_path = os.path.join(output_dir, f"{song_id}.mid")
        create_midi_file(song_data["notes"], output_path)
        print(f"Created: {output_path} ({song_data['name']})")

    print(f"\nTotal MIDI files created: {len(MELODIES)}")
    return output_dir


def midi_file_to_chroma(midi_path: str, sr: int = 16000, hop_length: int = 512) -> list[list[float]]:
    """
    Synthesize a MIDI file to audio and compute chroma_cqt.

    This ensures the reference chroma is in the SAME domain as the query
    chroma extracted from real audio uploads (both use librosa.feature.chroma_cqt).
    Using one-hot encoding from note numbers creates a domain mismatch with
    real audio chroma, causing poor matching accuracy.

    Pipeline:
        1. Parse MIDI file for note events (start time, note, duration)
        2. Synthesize audio using sine waves with harmonics + envelope
        3. Compute chroma_cqt on synthesized audio
        4. Normalize columns to unit energy

    Args:
        midi_path: Path to the MIDI file
        sr: Sample rate (must match Config.SAMPLE_RATE)
        hop_length: Hop length for chroma computation (must match Config.HOP_LENGTH)

    Returns:
        12×N list of lists (chromagram), or empty list if MIDI has no notes
    """
    import librosa

    mid = mido.MidiFile(midi_path)

    # Parse MIDI events into (start_time, note, duration) tuples
    tempo = 500000  # default 120 BPM
    events = []

    for track in mid.tracks:
        current_time = 0.0
        active_notes = {}  # note -> start_time

        for msg in track:
            current_time += mido.tick2second(msg.time, mid.ticks_per_beat, tempo)

            if msg.type == "set_tempo":
                tempo = msg.tempo
            elif msg.type == "note_on" and msg.velocity > 0:
                active_notes[msg.note] = current_time
            elif msg.type == "note_off" or (
                msg.type == "note_on" and msg.velocity == 0
            ):
                if msg.note in active_notes:
                    start = active_notes.pop(msg.note)
                    duration = current_time - start
                    events.append((start, msg.note, max(duration, 0.05)))

    if not events:
        return []

    # Calculate total duration and allocate audio buffer
    max_time = max(start + dur for start, _, dur in events)
    total_samples = int((max_time + 0.5) * sr)
    audio = np.zeros(total_samples, dtype=np.float32)

    # Synthesize audio: sine waves with harmonics + attack/decay envelope
    for start_time, note, duration in events:
        freq = float(librosa.midi_to_hz(note))
        n_samples = int(duration * sr)
        if n_samples < 1:
            continue

        t = np.arange(n_samples, dtype=np.float32) / sr

        # Fundamental + harmonics for richer spectral content
        signal = np.zeros(n_samples, dtype=np.float32)
        harmonic_weights = [1.0, 0.5, 0.25, 0.12]  # fundamental + 3 harmonics
        for h, weight in enumerate(harmonic_weights):
            h_freq = freq * (h + 1)
            if h_freq < sr / 2:  # Nyquist limit
                signal += weight * np.sin(2 * np.pi * h_freq * t)

        # Apply attack/decay envelope to avoid clicks
        attack_samples = min(int(0.01 * sr), n_samples)
        decay_samples = min(int(0.05 * sr), n_samples)
        envelope = np.ones(n_samples, dtype=np.float32)
        if attack_samples > 0:
            envelope[:attack_samples] = np.linspace(0, 1, attack_samples)
        if decay_samples > 0:
            envelope[-decay_samples:] = np.linspace(1, 0, decay_samples)

        signal *= envelope * 0.3  # scale to avoid clipping

        # Mix into audio buffer
        start_idx = int(start_time * sr)
        end_idx = min(start_idx + n_samples, total_samples)
        audio[start_idx:end_idx] += signal[: end_idx - start_idx]

    # Compute chroma_cens (same as extract_chroma in pitch_extractor.py)
    chroma = librosa.feature.chroma_cens(
        y=audio,
        sr=sr,
        hop_length=hop_length,
        n_chroma=12,
    )

    # Normalize columns to unit energy
    col_norms = np.linalg.norm(chroma, axis=0, keepdims=True)
    col_norms[col_norms == 0] = 1.0
    chroma = chroma / col_norms

    return chroma.tolist()


def seed_postgres(connection_string: str):
    """
    Seed the PostgreSQL database with melody data.

    Args:
        connection_string: PostgreSQL connection URL
    """
    import psycopg2

    # First generate MIDI files
    midi_dir = generate_all_midi_files()

    # Connect to PostgreSQL
    conn = psycopg2.connect(connection_string)
    cursor = conn.cursor()

    # Read and execute schema
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    with open(schema_path, "r") as f:
        cursor.execute(f.read())

    # Ensure chroma_contour column exists (for existing databases)
    try:
        cursor.execute(
            "ALTER TABLE songs ADD COLUMN IF NOT EXISTS chroma_contour FLOAT[][] DEFAULT NULL"
        )
        conn.commit()
    except Exception:
        conn.rollback()

    # Clear existing data to re-seed with chroma
    cursor.execute("DELETE FROM songs")

    # Insert melodies
    for song_id, song_data in MELODIES.items():
        contour = np.array(song_data["notes"], dtype=float)
        contour_normalized = contour - np.mean(contour)

        # Compute chroma features by synthesizing MIDI → audio → chroma_cqt
        midi_path = os.path.join(midi_dir, f"{song_id}.mid")
        chroma = midi_file_to_chroma(midi_path)

        if not chroma or len(chroma) == 0:
            print(f"WARNING: Empty chroma for {song_data['name']}, skipping chroma")
            chroma = None

        cursor.execute(
            """
            INSERT INTO songs (name, artist, midi_filename, pitch_contour, chroma_contour)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                song_data["name"],
                song_data["artist"],
                f"{song_id}.mid",
                contour_normalized.tolist(),
                chroma,
            ),
        )
        chroma_info = f"12×{len(chroma[0])}" if chroma else "NONE"
        print(f"Seeded: {song_data['name']} (chroma shape: {chroma_info})")

    conn.commit()
    cursor.close()
    conn.close()
    print(f"\nDatabase seeded with {len(MELODIES)} songs (with synthesized chroma)!")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="QBH Database Seeder")
    parser.add_argument(
        "--db",
        type=str,
        help="PostgreSQL connection string (e.g., postgresql://user:pass@host/db)",
    )
    parser.add_argument(
        "--midi-only",
        action="store_true",
        help="Only generate MIDI files, don't seed PostgreSQL",
    )
    args = parser.parse_args()

    if args.midi_only or not args.db:
        print("=== Generating MIDI files only ===")
        generate_all_midi_files()
    else:
        print("=== Seeding PostgreSQL database ===")
        seed_postgres(args.db)
