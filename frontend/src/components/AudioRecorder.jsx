import { useAudioRecorder } from "../hooks/useAudioRecorder";
import WaveformVisualizer from "./WaveformVisualizer";

/**
 * Audio recorder component with record/stop buttons,
 * timer display, and playback controls.
 */
export default function AudioRecorder({ onRecordingComplete, disabled }) {
  const {
    isRecording,
    audioBlob,
    audioUrl,
    duration,
    error,
    analyserRef,
    startRecording,
    stopRecording,
    resetRecording,
  } = useAudioRecorder();

  function handleStop() {
    stopRecording();
  }

  function handleSend() {
    if (audioBlob) {
      onRecordingComplete(audioBlob);
    }
  }

  function handleReset() {
    resetRecording();
  }

  function formatTime(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, "0")}`;
  }

  return (
    <div className="recorder">
      {/* Waveform */}
      <WaveformVisualizer analyserRef={analyserRef} isRecording={isRecording} />

      {/* Timer */}
      <div className={`recorder-timer ${isRecording ? "recording" : ""}`}>
        {formatTime(duration)}
      </div>

      {/* Controls */}
      <div className="recorder-controls">
        {!isRecording && !audioBlob && (
          <button
            className="btn-record"
            onClick={startRecording}
            disabled={disabled}
            id="btn-start-recording"
          >
            <span className="btn-record-icon" />
            Start Recording
          </button>
        )}

        {isRecording && (
          <button className="btn-stop" onClick={handleStop} id="btn-stop-recording">
            <span className="btn-stop-icon" />
            Stop
          </button>
        )}

        {audioBlob && !isRecording && (
          <div className="recorder-actions">
            <audio src={audioUrl} controls className="audio-preview" />
            <div className="recorder-action-buttons">
              <button className="btn-reset" onClick={handleReset} id="btn-reset">
                ↺ Re-record
              </button>
              <button
                className="btn-search"
                onClick={handleSend}
                disabled={disabled}
                id="btn-search"
              >
                🔍 Search Song
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Error */}
      {error && <div className="recorder-error">{error}</div>}
    </div>
  );
}
