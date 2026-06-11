import { useState } from "react";
import AudioRecorder from "./components/AudioRecorder";
import ResultList from "./components/ResultList";
import SearchStatus from "./components/SearchStatus";
import { searchByAudio } from "./services/api";
import "./App.css";

function App() {
  const [status, setStatus] = useState("idle");
  const [results, setResults] = useState(null);
  const [processingTime, setProcessingTime] = useState(null);
  const [errorMsg, setErrorMsg] = useState(null);
  const [recognizedText, setRecognizedText] = useState(null);

  const isProcessing = ["uploading", "analyzing", "matching"].includes(status);

  async function handleSearch(audioBlob, filename = "recording.wav") {
    try {
      setErrorMsg(null);
      setResults(null);
      setStatus("uploading");

      setTimeout(() => setStatus("analyzing"), 500);

      const response = await searchByAudio(audioBlob, filename);

      setStatus("done");

      if (response.success && response.results) {
        setResults(response.results);
        setProcessingTime(response.processingTime);
        setRecognizedText(response.recognized_text);
      } else {
        setErrorMsg(response.error || "No results found");
        setStatus("error");
      }
    } catch (err) {
      console.error("Search error:", err);
      setErrorMsg(err.response?.data?.error || err.message || "Search failed");
      setStatus("error");
    }
  }

  function handleRecordingComplete(audioBlob) {
    handleSearch(audioBlob, "recording.wav");
  }

  return (
    <div className="app">
      {/* Background decoration */}
      <div className="bg-glow bg-glow-1" />
      <div className="bg-glow bg-glow-2" />
      <div className="bg-glow bg-glow-3" />

      {/* Header */}
      <header className="app-header">
        <div className="logo">
          <span className="logo-icon">🎤</span>
          <h1>LyricsFind</h1>
        </div>
        <p className="subtitle">Sing or speak lyrics, find the song</p>
      </header>

      {/* Main Content */}
      <main className="app-main">
        {/* Input Card */}
        <div className="glass-card input-card">
          {/* Tab Content */}
          <div className="tab-content">
            <AudioRecorder
              onRecordingComplete={handleRecordingComplete}
              disabled={isProcessing}
            />
          </div>

          {/* Status */}
          <SearchStatus status={status} />
        </div>

        {/* Error */}
        {errorMsg && (
          <div className="error-banner">
            <span>⚠️ {errorMsg}</span>
            <button onClick={() => { setErrorMsg(null); setStatus("idle"); }}>✕</button>
          </div>
        )}

        {/* Results */}
        <ResultList results={results} processingTime={processingTime} recognizedText={recognizedText} />
      </main>

      {/* Footer */}
      <footer className="app-footer">
        <p>Query by Lyrics System • Powered by Speech-to-Text</p>
      </footer>
    </div>
  );
}

export default App;
