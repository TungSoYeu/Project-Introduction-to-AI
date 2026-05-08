import librosa
import numpy as np

C = np.ones((10, 5)) # N=10, M=5
D, wp = librosa.sequence.dtw(C=C, subseq=True)
print("D shape:", D.shape)
print("wp max along axis 0:", wp[:, 0].max())
print("wp max along axis 1:", wp[:, 1].max())

C2 = np.ones((5, 10)) # N=5, M=10
D2, wp2 = librosa.sequence.dtw(C=C2, subseq=True)
print("D2 shape:", D2.shape)
print("wp2 max along axis 0:", wp2[:, 0].max())
print("wp2 max along axis 1:", wp2[:, 1].max())
