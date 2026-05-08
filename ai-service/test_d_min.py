import librosa
import numpy as np
from scipy.spatial.distance import cdist

A = np.random.rand(12, 407) # query
B = np.random.rand(12, 100) # ref, so C is (100, 407)
C = cdist(A.T, B.T).T

D, wp = librosa.sequence.dtw(C=C, subseq=True)
print("wp[0]:", wp[0])
print("D[wp[0,0], wp[0,1]]:", D[wp[0,0], wp[0,1]])
print("min D[-1, :]:", np.min(D[-1, :]))
