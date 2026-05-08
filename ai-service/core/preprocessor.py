"""
Audio Preprocessor Module
Handles loading, resampling, noise reduction and normalization of audio files.
"""

import numpy as np
import librosa
import soundfile as sf
from config import Config


def load_and_preprocess(audio_path: str) -> tuple[np.ndarray, int]:
    """
    Load an audio file and preprocess it for pitch extraction.

    Steps:
        1. Load audio file (any format supported by librosa)
        2. Resample to target sample rate (16kHz)
        3. Convert to mono if stereo
        4. Trim leading/trailing silence
        5. Normalize amplitude

    Args:
        audio_path: Path to the audio file

    Returns:
        Tuple of (preprocessed audio signal, sample rate)
    """
    # Load audio - librosa handles format conversion automatically
    y, sr = librosa.load(audio_path, sr=Config.SAMPLE_RATE, mono=True)

    # Validate duration
    duration = len(y) / sr
    if duration < Config.MIN_QUERY_DURATION:
        raise ValueError(
            f"Audio too short: {duration:.1f}s "
            f"(minimum {Config.MIN_QUERY_DURATION}s)"
        )
    if duration > Config.MAX_QUERY_DURATION:
        raise ValueError(
            f"Audio too long: {duration:.1f}s "
            f"(maximum {Config.MAX_QUERY_DURATION}s)"
        )

    # Trim silence from beginning and end
    y_trimmed, _ = librosa.effects.trim(y, top_db=20)

    # If trimming removed too much, use original
    if len(y_trimmed) < sr * Config.MIN_QUERY_DURATION:
        y_trimmed = y

    # Normalize amplitude to [-1, 1]
    max_amp = np.max(np.abs(y_trimmed))
    if max_amp > 0:
        y_trimmed = y_trimmed / max_amp

    return y_trimmed, sr


def get_audio_duration(audio_path: str) -> float:
    """Get the duration of an audio file in seconds."""
    y, sr = librosa.load(audio_path, sr=None)
    return len(y) / sr
