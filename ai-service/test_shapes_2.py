import numpy as np
import librosa
from scipy.spatial.distance import cdist

A = np.random.rand(12, 407) # query
B = np.random.rand(12, 671) # ref

cost_matrix = cdist(A.T, B.T, metric="cosine") # shape (407, 671)
C = cost_matrix.T # shape (671, 407)

D, wp = librosa.sequence.dtw(C=C, subseq=True, backtrack=True)
print(f"D shape: {D.shape}")
print(f"wp shape: {wp.shape}, wp[0]: {wp[0]}")
try:
    print("Trying D[wp[0, 0], wp[0, 1]]...")
    cost = D[wp[0, 0], wp[0, 1]]
    print(f"cost: {cost}")
except Exception as e:
    print(f"Error: {e}")

try:
    print("Trying D[wp[0, 1], wp[0, 0]]...")
    cost = D[wp[0, 1], wp[0, 0]]
    print(f"cost: {cost}")
except Exception as e:
    print(f"Error: {e}")

try:
    print("Trying D[-1, -1] and D.max()...")
    print(f"Max in D: {D.max()}")
except Exception as e:
    print(f"Error: {e}")
