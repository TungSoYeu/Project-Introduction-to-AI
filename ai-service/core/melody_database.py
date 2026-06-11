"""
Lyrics Database Module
Manages the song database: loading lyrics from PostgreSQL,
and performing fuzzy string matching.
"""

from typing import List, Dict
from thefuzz import process, fuzz

class LyricsDatabase:
    """
    Manages the song database and performs fuzzy lyrics matching.
    """

    def __init__(self):
        # Database in-memory. Structure: 
        # {song_id: {id, name, artist, lyrics, duration_seconds}}
        self._songs: Dict[int, Dict] = {}

    def load_from_postgres(self, connection_string: str) -> int:
        """
        Load songs and lyrics from PostgreSQL database.
        """
        import psycopg2

        try:
            conn = psycopg2.connect(connection_string)
            cursor = conn.cursor()
            
            self._songs.clear()
            
            # Load songs
            cursor.execute("SELECT id, name, artist, lyrics, duration_seconds FROM songs")
            for row in cursor.fetchall():
                song_id = row[0]
                self._songs[song_id] = {
                    "id": song_id,
                    "name": row[1],
                    "artist": row[2] or "Unknown",
                    "lyrics": row[3] or "",
                    "duration_seconds": row[4]
                }
                
            cursor.close()
            conn.close()
            print(f"[LyricsDB] Loaded {len(self._songs)} songs with lyrics from PostgreSQL")
            return len(self._songs)

        except Exception as e:
            print(f"[LyricsDB] PostgreSQL connection failed: {e}")
            return 0

    def match_lyrics(self, recognized_text: str) -> List[Dict]:
        """
        Finds the best matching songs based on recognized text using fuzzy string matching.
        """
        if not recognized_text or not self._songs:
            return []

        # Prepare choices for thefuzz
        # dict of {song_id: lyrics}
        choices = {song_id: song["lyrics"] for song_id, song in self._songs.items() if song["lyrics"]}
        
        if not choices:
            return []

        # Use thefuzz to extract top matches
        # extract() returns list of tuples: (matched_string, score, match_key)
        # We use partial_ratio because the user might only sing a part of the song
        matches = process.extract(
            recognized_text, 
            choices, 
            scorer=fuzz.partial_ratio, 
            limit=10
        )

        results = []
        for index, (matched_lyrics, score, song_id) in enumerate(matches):
            song_data = self._songs[song_id]
            
            # Simulated distance for compatibility with frontend (0 means perfect match)
            distance = round(100.0 - score, 2)
            
            results.append({
                "song_id": song_id,
                "song_name": song_data.get("name", f"Song {song_id}"),
                "artist": song_data.get("artist", "Unknown"),
                "distance": distance,
                "confidence": round(score, 1),
                "matched_lyrics_snippet": matched_lyrics[:100] + "..." if len(matched_lyrics) > 100 else matched_lyrics
            })
            
        return results

    def get_song_count(self) -> int:
        return len(self._songs)

    def get_song_list(self) -> list[dict]:
        return list(self._songs.values())

    def get_all(self) -> dict:
        return self._songs

# Singleton instance
melody_db = LyricsDatabase()
