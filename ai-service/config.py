import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Configuration for the AI Microservice."""

    # Audio processing
    SAMPLE_RATE = 16000          # Hz - standard for speech/humming
    FRAME_LENGTH = 2048          # samples (~128ms at 16kHz)
    HOP_LENGTH = 512             # samples (~32ms at 16kHz)
    FMIN = 60                    # Hz - minimum pitch (below typical humming)
    FMAX = 600                   # Hz - maximum pitch (above typical humming)

    # DTW parameters
    TOP_N_RESULTS = 5            # Number of top matches to return
    MAX_QUERY_DURATION = 300      # seconds
    MIN_QUERY_DURATION = 2       # seconds

    # File paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    MIDI_DIR = os.path.join(BASE_DIR, "data", "midi")
    UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")

    # Database
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "postgresql://localhost:5432/qbh_db"
    )

    # Flask
    PORT = int(os.getenv("AI_SERVICE_PORT", 5000))
    DEBUG = os.getenv("FLASK_DEBUG", "true").lower() == "true"

    @classmethod
    def ensure_dirs(cls):
        """Create necessary directories if they don't exist."""
        os.makedirs(cls.MIDI_DIR, exist_ok=True)
        os.makedirs(cls.UPLOAD_DIR, exist_ok=True)
