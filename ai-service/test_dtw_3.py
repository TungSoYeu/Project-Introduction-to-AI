import sys, os
sys.path.insert(0, r'e:\Introduction to AI Project\ai-service')
from core.melody_database import melody_db
from core.dtw_matcher import find_matches
from config import Config
import numpy as np

Config.ensure_dirs()
melody_db.load_from_postgres(Config.DATABASE_URL)
database = melody_db.get_all()

hb_key = None
for k, v in database.items():
    if 'Happy Birthday' in v['name']:
        hb_key = k
        break

print(f"Happy Birthday Key: {hb_key}")
ref_chroma = database[hb_key]['chroma_contour']
print(f"Ref chroma shape: {np.array(ref_chroma).shape}")

results = find_matches(np.array(ref_chroma), database, algorithm='chroma')
print('\nResults for exact match:')
for r in results[:5]:
    print(f"  [{r['song_name']}] dist={r['distance']}, conf={r['confidence']}")

shifted = np.roll(np.array(ref_chroma), shift=3, axis=0)
results = find_matches(shifted, database, algorithm='chroma')
print('\nResults for 3-semitone shifted match:')
for r in results[:5]:
    print(f"  [{r['song_name']}] dist={r['distance']}, conf={r['confidence']}")

# Now let's try the real audio query
import librosa
query_path = r"e:\Introduction to AI Project\ai-service\uploads\query_1778066767_query-1778066767784-620996639.wav"
if os.path.exists(query_path):
    print("\nFound real upload query, extracting chroma...")
    from core.pitch_extractor import extract_chroma
    query_chroma = extract_chroma(query_path)
    print(f"Query chroma shape: {query_chroma.shape}")
    results = find_matches(query_chroma, database, algorithm='chroma')
    print('\nResults for REAL UPLOAD MATCH:')
    for r in results[:5]:
        print(f"  [{r['song_name']}] dist={r['distance']}, conf={r['confidence']}")
