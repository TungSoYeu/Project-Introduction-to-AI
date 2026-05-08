import { useState } from "react";
import AudioRecorder from "./components/AudioRecorder";
import FileUploader from "./components/FileUploader";
import ResultList from "./components/ResultList";
import SearchStatus from "./components/SearchStatus";
import { searchByAudio } from "./services/api";
import "./App.css";

function App() {
  const [status, setStatus] = useState("idle");
  const [results, setResults] = useState(null);
  const [processingTime, setProcessingTime] = useState(null);
  const [errorMsg, setErrorMsg] = useState(null);
  const [activeTab, setActiveTab] = useState("record"); // "record" | "upload"

  const isProcessing = ["uploading", "analyzing", "matching"].includes(status);

  async function handleSearch(audioBlob, filename = "recording.wav", source = "record") {
    try {
      setErrorMsg(null);
      setResults(null);
      setStatus("uploading");

      setTimeout(() => setStatus("analyzing"), 500);

      const response = await searchByAudio(audioBlob, filename, source);

      setStatus("done");

      if (response.success && response.results) {
        setResults(response.results);
        setProcessingTime(response.processingTime);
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
    handleSearch(audioBlob, "recording.wav", "record");
  }

  function handleFileSelect(file) {
    handleSearch(file, file.name, "upload");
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
          <span className="logo-icon">🎵</span>
          <h1>MelodyFind</h1>
        </div>
        <p className="subtitle">Hum a melody, find the song</p>
      </header>

      {/* Main Content */}
      <main className="app-main">
        {/* Input Card */}
        <div className="glass-card input-card">
          {/* Tabs */}
          <div className="tab-bar">
            <button
              className={`tab ${activeTab === "record" ? "active" : ""}`}
              onClick={() => setActiveTab("record")}
              id="tab-record"
            >
              🎤 Record
            </button>
            <button
              className={`tab ${activeTab === "upload" ? "active" : ""}`}
              onClick={() => setActiveTab("upload")}
              id="tab-upload"
            >
              📁 Upload
            </button>
          </div>

          {/* Tab Content */}
          <div className="tab-content">
            {activeTab === "record" ? (
              <AudioRecorder
                onRecordingComplete={handleRecordingComplete}
                disabled={isProcessing}
              />
            ) : (
              <FileUploader
                onFileSelect={handleFileSelect}
                disabled={isProcessing}
              />
            )}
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
        <ResultList results={results} processingTime={processingTime} />
      </main>

      {/* Footer */}
      <footer className="app-footer">
        <p>Query by Humming System • Powered by DTW + pYIN</p>
      </footer>
    </div>
  );
}

export default App;
