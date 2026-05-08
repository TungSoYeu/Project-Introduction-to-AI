/**
 * Search status component.
 * Shows loading animation and progress states during processing.
 */
export default function SearchStatus({ status }) {
  const statusConfig = {
    idle: { icon: "🎤", text: "Ready to search", color: "#94a3b8" },
    recording: { icon: "🔴", text: "Recording...", color: "#ef4444" },
    uploading: { icon: "📤", text: "Uploading audio...", color: "#3b82f6" },
    analyzing: { icon: "🔍", text: "Analyzing melody...", color: "#a855f7" },
    matching: { icon: "🎵", text: "Finding matches...", color: "#6366f1" },
    done: { icon: "✅", text: "Search complete!", color: "#22c55e" },
    error: { icon: "❌", text: "Something went wrong", color: "#ef4444" },
  };

  const config = statusConfig[status] || statusConfig.idle;
  const isProcessing = ["uploading", "analyzing", "matching"].includes(status);

  return (
    <div className={`search-status ${status}`}>
      <span className="status-icon">{config.icon}</span>
      <span className="status-text" style={{ color: config.color }}>
        {config.text}
      </span>
      {isProcessing && (
        <div className="status-spinner">
          <div className="spinner-dot" />
          <div className="spinner-dot" />
          <div className="spinner-dot" />
        </div>
      )}
    </div>
  );
}
