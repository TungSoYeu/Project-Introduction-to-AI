"""
Lyrics Search AI Microservice - Flask Application
Provides REST API endpoints for speech-to-text and lyrics matching.
"""

import os
import time
import traceback
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename

from config import Config
from core.speech_recognizer import SpeechRecognizer
from core.melody_database import melody_db


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)
    CORS(app)

    Config.ensure_dirs()

    # ─── Load melody database on startup ─────────────────────────
    print("[Lyrics Search AI] Loading lyrics database...")
    try:
        count = melody_db.load_from_postgres(Config.DATABASE_URL)
        if count == 0:
            print("[Lyrics Search AI] WARNING: No songs loaded! Please seed the database.")
    except Exception as e:
        print(f"[Lyrics Search AI] Database load error: {e}")

    recognizer = SpeechRecognizer()

    # ─── Routes ──────────────────────────────────────────────────

    @app.route("/health", methods=["GET"])
    def health_check():
        """Health check endpoint."""
        return jsonify({
            "status": "ok",
            "service": "Lyrics Search AI Microservice",
            "songs_loaded": melody_db.get_song_count(),
        })

    @app.route("/analyze", methods=["POST"])
    def analyze_audio():
        """
        Analyze an uploaded audio file (Speech-to-Text) and find matching songs.

        Expects: multipart/form-data with 'audio' file field
        Returns: JSON with recognized text and top-N matching songs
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

            # Transcribe audio to text
            print("[Lyrics Search AI] Transcribing audio...")
            recognized_text = recognizer.transcribe_audio(filepath)
            try:
                print(f"[Lyrics Search AI] Recognized Text: '{recognized_text}'")
            except UnicodeEncodeError:
                print("[Lyrics Search AI] Recognized Text: <Unicode Text>")


            if not recognized_text:
                return jsonify({
                    "success": False,
                    "error": "Could not understand audio. Please sing or speak clearly.",
                    "recognized_text": "",
                    "results": []
                }), 200

            algorithm = "speech-to-text (fuzzy match)"

            # Compare against database
            if melody_db.get_song_count() == 0:
                return jsonify({
                    "error": "No songs in database. Please seed the database.",
                    "results": [],
                }), 200

            results = melody_db.match_lyrics(recognized_text)

            # Debug: log results
            for r in results:
                try:
                    print(f"  [{r['song_name']}] distance={r['distance']}, confidence={r['confidence']}%")
                except UnicodeEncodeError:
                    print(f"  [<Unicode Song Name>] distance={r['distance']}, confidence={r['confidence']}%")

            # Calculate processing time
            processing_time = round(time.time() - start_time, 3)

            return jsonify({
                "success": True,
                "recognized_text": recognized_text,
                "results": [
                    {
                        "rank": i + 1,
                        "songId": r["song_id"],
                        "songName": r["song_name"],
                        "artist": r["artist"],
                        "distance": r["distance"],
                        "confidence": r["confidence"],
                        "matchedSnippet": r.get("matched_lyrics_snippet", "")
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
