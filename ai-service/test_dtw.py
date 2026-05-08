import os
import numpy as np
import librosa
from core.melody_database import melody_db
from database.seed import midi_file_to_chroma
from core.dtw_matcher import find_matches
from config import Config

Config.ensure_dirs()
melody_db.load_from_postgres(Config.DATABASE_URL)
database = melody_db.get_all()

# Get chroma for happy birthday directly
ref_chroma = database['happy_birthday']['chroma_contour']
print(f"Ref chroma shape: {np.array(ref_chroma).shape}")

# Now query it using the same chroma (should be 0 distance)
results = find_matches(np.array(ref_chroma), database, algorithm="chroma")
print("\nResults for exact match:")
for r in results[:3]:
    print(f"  [{r['song_name']}] dist={r['distance']}, conf={r['confidence']}")

# Now query with a shifted version (e.g., up 3 semitones)
shifted = np.roll(np.array(ref_chroma), shift=3, axis=0)
results = find_matches(shifted, database, algorithm="chroma")
print("\nResults for 3-semitone shifted match:")
for r in results[:3]:
    print(f"  [{r['song_name']}] dist={r['distance']}, conf={r['confidence']}")

# Let's inspect Jingle Bells distance
print("\nJingle Bells vs Happy Birthday:")
for r in results:
    if r['song_id'] == 'jingle_bells':
        print(f"  [Jingle Bells] dist={r['distance']}, conf={r['confidence']}")
