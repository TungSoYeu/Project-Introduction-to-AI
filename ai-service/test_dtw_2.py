import sys, os
sys.path.insert(0, r'e:\Introduction to AI Project\ai-service')
from core.melody_database import melody_db
from core.dtw_matcher import find_matches
from config import Config
import numpy as np

Config.ensure_dirs()
melody_db.load_from_postgres(Config.DATABASE_URL)
database = melody_db.get_all()

ref_chroma = database['happy_birthday']['chroma_contour']
print(f'Ref chroma shape: {np.array(ref_chroma).shape}')

results = find_matches(np.array(ref_chroma), database, algorithm='chroma')
print('\nResults for exact match:')
for r in results[:5]:
    print(f"  [{r['song_name']}] dist={r['distance']}, conf={r['confidence']}")

shifted = np.roll(np.array(ref_chroma), shift=3, axis=0)
results = find_matches(shifted, database, algorithm='chroma')
print('\nResults for 3-semitone shifted match:')
for r in results[:5]:
    print(f"  [{r['song_name']}] dist={r['distance']}, conf={r['confidence']}")
