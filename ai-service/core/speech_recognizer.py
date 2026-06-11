import speech_recognition as sr
import os

class SpeechRecognizer:
    def __init__(self):
        self.recognizer = sr.Recognizer()

    def transcribe_audio(self, filepath: str) -> str:
        """
        Transcribe an audio file to text using Google Web Speech API.
        Supports WAV, AIFF, AIFF-C, FLAC.
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Audio file not found: {filepath}")

        # The backend/frontend uses Web Audio API and encodes to WAV.
        try:
            with sr.AudioFile(filepath) as source:
                # Read the entire audio file
                audio_data = self.recognizer.record(source)
                
            # Recognize speech using Google Speech Recognition
            # Use vi-VN as primary, fallback to en-US can be done if needed, 
            # but Google STT auto-detects pretty well or we can specify the language.
            # Let's specify vi-VN since most test songs are Vietnamese or it can handle basic English.
            try:
                text = self.recognizer.recognize_google(audio_data, language="vi-VN")
                return text
            except sr.UnknownValueError:
                # If Vietnamese fails or nothing recognized, try English
                try:
                    text = self.recognizer.recognize_google(audio_data, language="en-US")
                    return text
                except sr.UnknownValueError:
                    return "" # Could not understand audio
            except sr.RequestError as e:
                raise Exception(f"Could not request results from Google Speech Recognition service; {e}")

        except Exception as e:
            raise Exception(f"Error processing audio file for speech recognition: {str(e)}")
