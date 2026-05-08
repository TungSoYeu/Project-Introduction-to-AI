"""
QBH AI Microservice - Flask Application
Provides REST API endpoints for audio analysis and melody matching.
"""

import os
import time
import traceback
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename

from config import Config
from core.pitch_extractor import extract_pitch, extract_chroma
from core.dtw_matcher import find_matches
from core.melody_database import melody_db


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)
    CORS(app)

    Config.ensure_dirs()

    # ─── Load melody database on startup ─────────────────────────
    print("[QBH AI Service] Loading melody database...")
    try:
        count = melody_db.load_from_postgres(Config.DATABASE_URL)
        if count == 0:
            print("[QBH AI Service] WARNING: No songs loaded! Add MIDI files to data/midi/ or seed the database.")
    except Exception as e:
        print(f"[QBH AI Service] Database load error: {e}")

    # ─── Routes ──────────────────────────────────────────────────

    @app.route("/health", methods=["GET"])
    def health_check():
        """Health check endpoint."""
        return jsonify({
            "status": "ok",
            "service": "QBH AI Microservice",
            "songs_loaded": melody_db.get_song_count(),
        })

    @app.route("/analyze", methods=["POST"])
    def analyze_audio():
        """
        Analyze an uploaded audio file and find matching songs.

        Expects: multipart/form-data with 'audio' file field
        Returns: JSON with top-N matching songs
        """
        start_time = time.time()

        # Validate request
        if "audio" not in request.files:
            return jsonify({"error": "No audio file provided"}), 400

        audio_file = request.files["audio"]
        if audio_file.filename == "":
            return jsonify({"error": "Empty filename"}), 400

        # Save uploaded file temporarily
        filename = secure_filename(audio_file.filename or "query.wav")
        filepath = os.path.join(Config.UPLOAD_DIR, f"query_{int(time.time())}_{filename}")

        try:
            audio_file.save(filepath)

            # Determine which algorithm to use based on source
            source = request.form.get("source", "record")
            print(f"[QBH AI Service] Source: {source}, Algorithm: {'chroma' if source == 'upload' else 'pitch'}")

            if source == "upload":
                # Polyphonic audio: use Chroma Subsequence DTW
                query_features = extract_chroma(filepath)
                algorithm = "chroma"
            else:
                # Humming/recording: use pYIN + 1D DTW
                query_features = extract_pitch(filepath)
                algorithm = "pitch"

            # Compare against database using DTW
            database = melody_db.get_all()
            if not database:
                return jsonify({
                    "error": "No songs in database. Please add MIDI files.",
                    "results": [],
                }), 200

            results = find_matches(query_features, database, algorithm=algorithm)

            # Debug: log results
            for r in results:
                print(f"  [{r['song_name']}] distance={r['distance']}, confidence={r['confidence']}%")

            # Calculate processing time
            processing_time = round(time.time() - start_time, 3)

            return jsonify({
                "success": True,
                "results": [
                    {
                        "rank": i + 1,
                        "songId": r["song_id"],
                        "songName": r["song_name"],
                        "artist": r["artist"],
                        "distance": r["distance"],
                        "confidence": r["confidence"],
                    }
                    for i, r in enumerate(results)
                ],
                "queryInfo": {
                    "algorithm": algorithm,
                    "databaseSize": melody_db.get_song_count(),
                },
                "processingTime": processing_time,
            })

        except ValueError as e:
            return jsonify({"error": str(e)}), 400
        except Exception as e:
            traceback.print_exc()
            return jsonify({"error": f"Analysis failed: {str(e)}"}), 500
        finally:
            # Clean up temporary file
            if os.path.exists(filepath):
                os.remove(filepath)

    @app.route("/songs", methods=["GET"])
    def list_songs():
        """List all songs in the database."""
        return jsonify({
            "songs": melody_db.get_song_list(),
            "total": melody_db.get_song_count(),
        })

    return app


# ─── Entry Point ─────────────────────────────────────────────────
if __name__ == "__main__":
    app = create_app()
    app.run(
        host="0.0.0.0",
        port=Config.PORT,
        debug=Config.DEBUG,
    )
