/**
 * Search results list component.
 * Displays top-N matching songs with confidence scores and animations.
 */
export default function ResultList({ results, processingTime, recognizedText }) {
  if (!results || results.length === 0) {
    return (
      <div className="results-empty">
        <div className="empty-icon">🎵</div>
        <p>No results yet. Record or upload a melody to search!</p>
      </div>
    );
  }

  function getConfidenceColor(confidence) {
    if (confidence >= 70) return "#22c55e";
    if (confidence >= 40) return "#eab308";
    return "#ef4444";
  }

  function getConfidenceLabel(confidence) {
    if (confidence >= 70) return "High Match";
    if (confidence >= 40) return "Moderate";
    return "Low Match";
  }

  return (
    <div className="results-container">
      <div className="results-header">
        <h2>🎶 Search Results</h2>
        {processingTime && (
          <span className="processing-time">
            Processed in {processingTime}s
          </span>
        )}
      </div>

      {recognizedText && (
        <div className="recognized-text-banner" style={{ background: "rgba(255,255,255,0.05)", padding: "12px", borderRadius: "8px", marginBottom: "16px", border: "1px solid rgba(255,255,255,0.1)" }}>
          <p style={{ margin: 0, fontSize: "0.9rem", color: "rgba(255,255,255,0.7)" }}>AI Nghe Được:</p>
          <p style={{ margin: "4px 0 0 0", fontStyle: "italic", fontWeight: "bold" }}>"{recognizedText}"</p>
        </div>
      )}

      <div className="results-list">
        {results.map((result, index) => (
          <div
            key={result.songId || index}
            className={`result-card ${index === 0 ? "top-result" : ""}`}
            style={{ animationDelay: `${index * 0.1}s` }}
          >
            <div className="result-rank">
              {index === 0 ? "👑" : `#${result.rank}`}
            </div>

            <div className="result-info">
              <h3 className="result-name">{result.songName}</h3>
              <p className="result-artist">{result.artist}</p>
              {result.matchedSnippet && (
                <p className="result-snippet" style={{ fontSize: "0.8rem", color: "rgba(255,255,255,0.5)", marginTop: "4px", fontStyle: "italic" }}>
                  "...{result.matchedSnippet}..."
                </p>
              )}
            </div>

            <div className="result-confidence">
              <div
                className="confidence-ring"
                style={{
                  background: `conic-gradient(${getConfidenceColor(result.confidence)} ${result.confidence * 3.6}deg, rgba(255,255,255,0.1) 0deg)`,
                }}
              >
                <span className="confidence-value">
                  {result.confidence}%
                </span>
              </div>
              <span
                className="confidence-label"
                style={{ color: getConfidenceColor(result.confidence) }}
              >
                {getConfidenceLabel(result.confidence)}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
