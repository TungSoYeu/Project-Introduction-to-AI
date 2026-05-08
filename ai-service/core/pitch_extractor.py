"""
Pitch Extractor Module
Extracts fundamental frequency (F0) contour from audio using pYIN algorithm.
Converts to MIDI note numbers and normalizes for key-invariant matching.
"""

import numpy as np
import librosa
from config import Config
from core.preprocessor import load_and_preprocess


def extract_pitch(audio_path: str) -> np.ndarray:
    """
    Extract pitch contour from an audio file.

    Pipeline:
        1. Load and preprocess audio
        2. Run pYIN pitch tracking (probabilistic YIN)
        3. Filter out unvoiced frames
        4. Convert Hz → MIDI note numbers
        5. Apply median filter to remove outliers
        6. Normalize to relative pitch (subtract mean)

    Args:
        audio_path: Path to the audio file

    Returns:
        Normalized pitch contour as numpy array of floats
    """
    # Step 1: Load and preprocess
    y, sr = load_and_preprocess(audio_path)

    # Step 2: pYIN pitch tracking
    # pYIN is more robust than YIN for noisy humming input
    f0, voiced_flag, voiced_probs = librosa.pyin(
        y,
        fmin=Config.FMIN,
        fmax=Config.FMAX,
        sr=sr,
        frame_length=Config.FRAME_LENGTH,
        hop_length=Config.HOP_LENGTH,
    )

    # Step 3: Filter unvoiced frames (NaN values)
    # Keep only frames where pitch was detected
    voiced_mask = voiced_flag & ~np.isnan(f0)
    f0_voiced = f0[voiced_mask]

    if len(f0_voiced) < 5:
        raise ValueError(
            "Could not detect enough pitch information. "
            "Please try humming more clearly."
        )

    # Step 4: Convert Hz to MIDI note numbers
    # MIDI note = 12 * log2(freq / 440) + 69
    midi_notes = librosa.hz_to_midi(f0_voiced)

    # Step 5: Median filter to smooth outliers
    midi_notes = _median_filter(midi_notes, kernel_size=5)

    # Step 6: Normalize - subtract mean for key invariance
    # This makes the contour independent of the singer's key
    midi_notes = midi_notes - np.mean(midi_notes)

    return midi_notes


def extract_pitch_from_signal(y: np.ndarray, sr: int) -> np.ndarray:
    """
    Extract pitch contour from a pre-loaded audio signal.
    Same pipeline as extract_pitch but accepts numpy array directly.
    """
    f0, voiced_flag, voiced_probs = librosa.pyin(
        y,
        fmin=Config.FMIN,
        fmax=Config.FMAX,
        sr=sr,
        frame_length=Config.FRAME_LENGTH,
        hop_length=Config.HOP_LENGTH,
    )

    voiced_mask = voiced_flag & ~np.isnan(f0)
    f0_voiced = f0[voiced_mask]

    if len(f0_voiced) < 5:
        raise ValueError("Not enough pitch information detected.")

    midi_notes = librosa.hz_to_midi(f0_voiced)
    midi_notes = _median_filter(midi_notes, kernel_size=5)
    midi_notes = midi_notes - np.mean(midi_notes)

    return midi_notes


def _median_filter(signal: np.ndarray, kernel_size: int = 5) -> np.ndarray:
    """
    Apply median filter to smooth pitch contour.
    Removes sudden jumps/outliers while preserving melody shape.

    Args:
        signal: Input pitch sequence
        kernel_size: Size of the median filter window (must be odd)

    Returns:
        Smoothed pitch sequence
    """
    from scipy.ndimage import median_filter as scipy_median
    return scipy_median(signal, size=kernel_size)


def extract_chroma(audio_path: str) -> np.ndarray:
    """
    Extract chromagram features from an audio file.

    Unlike pitch extraction (pYIN) which tracks a single F0,
    chromagram captures energy across all 12 pitch classes simultaneously.
    This makes it robust for polyphonic audio (full songs with instruments).

    Pipeline:
        1. Load and preprocess audio
        2. Compute CQT-based chromagram (12 × N matrix)
        3. Normalize each column to unit energy

    Args:
        audio_path: Path to the audio file

    Returns:
        12 × N numpy array (chromagram)
    """
    # Step 1: Load and preprocess
    y, sr = load_and_preprocess(audio_path)

    # Step 2: CENS-based chromagram
    # chroma_cens (Chroma Energy Normalized Statistics) is highly robust to 
    # differences in instrumentation and accompaniment, making it ideal for 
    # matching MIDI reference to full MP3 songs.
    chroma = librosa.feature.chroma_cens(
        y=y,
        sr=sr,
        hop_length=Config.HOP_LENGTH,
        n_chroma=12,
    )

    # Note: CENS already normalizes the columns, but we ensure it here
    col_norms = np.linalg.norm(chroma, axis=0, keepdims=True)
    col_norms[col_norms == 0] = 1.0
    chroma = chroma / col_norms

    return chroma
