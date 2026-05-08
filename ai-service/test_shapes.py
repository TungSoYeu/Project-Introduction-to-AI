import numpy as np
import librosa
from scipy.spatial.distance import cdist

A = np.random.rand(12, 407) # query
B = np.random.rand(12, 671) # ref

# cost_matrix shape: (407, 671)
cost_matrix = cdist(A.T, B.T, metric="cosine")
print(f"cost_matrix shape: {cost_matrix.shape}")

# C shape: (671, 407)
C = cost_matrix.T
print(f"C shape: {C.shape}")

D, wp = librosa.sequence.dtw(C=C, subseq=True, backtrack=True)
print(f"D shape: {D.shape}")
print(f"wp shape: {wp.shape}, wp[0]: {wp[0]}")
try:
    cost = D[wp[0, 0], wp[0, 1]]
    print(f"cost: {cost}")
except Exception as e:
    print(f"Error: {e}")
