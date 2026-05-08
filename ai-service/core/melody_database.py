"""
Melody Database Module
Manages the song database: loading MIDI files, caching pitch contours,
and interfacing with PostgreSQL.
"""

import os
import numpy as np
import mido
import librosa
from config import Config


class MelodyDatabase:
    """
    Manages the melody reference database.
    On startup, loads all pitch contours into memory for fast DTW matching.
    Supports both MIDI file loading and PostgreSQL storage.
    """

    def __init__(self):
        self._cache: dict = {}  # In-memory cache: {song_id: {name, contour, ...}}
        self._db_conn = None

    def load_from_midi_files(self) -> int:
        """
        Load all MIDI files from the configured MIDI directory.
        Extracts pitch contours and stores them in the cache.

        Returns:
            Number of songs loaded
        """
        midi_dir = Config.MIDI_DIR
        if not os.path.exists(midi_dir):
            print(f"[MelodyDB] MIDI directory not found: {midi_dir}")
            return 0

        count = 0
        for filename in sorted(os.listdir(midi_dir)):
            if not filename.lower().endswith((".mid", ".midi")):
                continue

            filepath = os.path.join(midi_dir, filename)
            try:
                contour = self._midi_to_pitch_contour(filepath)
                if len(contour) < 5:
                    print(f"[MelodyDB] Skipping {filename}: contour too short")
                    continue

                song_id = os.path.splitext(filename)[0]
                song_name = self._filename_to_title(song_id)

                self._cache[song_id] = {
                    "name": song_name,
                    "artist": "Unknown",
                    "contour": contour,
                    "midi_file": filename,
                }
                count += 1
                print(f"[MelodyDB] Loaded: {song_name} ({len(contour)} notes)")

            except Exception as e:
                print(f"[MelodyDB] Error loading {filename}: {e}")

        print(f"[MelodyDB] Total songs loaded: {count}")
        return count

    def load_from_postgres(self, connection_string: str = None) -> int:
        """
        Load pitch contours from PostgreSQL database.

        Args:
            connection_string: PostgreSQL connection URL

        Returns:
            Number of songs loaded
        """
        import psycopg2

        conn_str = connection_string or Config.DATABASE_URL
        try:
            conn = psycopg2.connect(conn_str)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, artist, pitch_contour, chroma_contour FROM songs "
                "WHERE pitch_contour IS NOT NULL"
            )

            count = 0
            for row in cursor.fetchall():
                song_id = str(row[0])
                self._cache[song_id] = {
                    "name": row[1],
                    "artist": row[2] or "Unknown",
                    "contour": np.array(row[3], dtype=float),
                    "chroma_contour": row[4],  # 12×N list or None
                }
                count += 1

            cursor.close()
            conn.close()
            print(f"[MelodyDB] Loaded {count} songs from PostgreSQL")
            return count

        except Exception as e:
            print(f"[MelodyDB] PostgreSQL connection failed: {e}")
            print("[MelodyDB] Falling back to MIDI files...")
            return self.load_from_midi_files()

    def get_all(self) -> dict:
        """Return the full in-memory database."""
        return self._cache

    def get_song(self, song_id: str) -> dict | None:
        """Get a single song by ID."""
        return self._cache.get(song_id)

    def get_song_count(self) -> int:
        """Return the number of songs in the database."""
        return len(self._cache)

    def get_song_list(self) -> list[dict]:
        """Return list of all songs (without contour data for API responses)."""
        return [
            {
                "id": sid,
                "name": data["name"],
                "artist": data["artist"],
            }
            for sid, data in self._cache.items()
        ]

    @staticmethod
    def _midi_to_pitch_contour(midi_path: str) -> np.ndarray:
        """
        Convert a MIDI file to a normalized pitch contour.

        Extracts note-on events from the MIDI file and converts
        them to a sequence of MIDI note numbers, then normalizes
        by subtracting the mean for key invariance.

        Args:
            midi_path: Path to the MIDI file

        Returns:
            Normalized pitch contour as numpy array
        """
        mid = mido.MidiFile(midi_path)
        notes = []

        for track in mid.tracks:
            for msg in track:
                if msg.type == "note_on" and msg.velocity > 0:
                    notes.append(float(msg.note))

        if not notes:
            return np.array([])

        contour = np.array(notes, dtype=float)

        # Normalize: subtract mean for key invariance
        contour = contour - np.mean(contour)

        return contour

    @staticmethod
    def _filename_to_title(filename: str) -> str:
        """Convert a filename like 'happy_birthday' to 'Happy Birthday'."""
        return filename.replace("_", " ").replace("-", " ").title()


# Singleton instance
melody_db = MelodyDatabase()
