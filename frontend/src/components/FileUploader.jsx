import { useRef, useState } from "react";

/**
 * File upload component with drag & drop support.
 * Accepts WAV, MP3, WebM audio files up to 50MB.
 */
export default function FileUploader({ onFileSelect, disabled }) {
  const [isDragging, setIsDragging] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const inputRef = useRef(null);

  const acceptedTypes = ["audio/wav", "audio/wave", "audio/x-wav", "audio/mpeg", "audio/mp3", "audio/webm"];
  const maxSize = 50 * 1024 * 1024; // 50MB

  function handleDragOver(e) {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  }

  function handleDragLeave(e) {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  }

  function handleDrop(e) {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    const file = e.dataTransfer.files[0];
    if (file) validateAndSelect(file);
  }

  function handleFileInput(e) {
    const file = e.target.files[0];
    if (file) validateAndSelect(file);
  }

  function validateAndSelect(file) {
    if (!acceptedTypes.includes(file.type)) {
      alert("Invalid file type. Please upload WAV, MP3, or WebM.");
      return;
    }
    if (file.size > maxSize) {
      alert("File too large. Maximum size is 50MB.");
      return;
    }

    setSelectedFile(file);
    onFileSelect(file);
  }

  function handleClick() {
    inputRef.current?.click();
  }

  return (
    <div
      className={`file-uploader ${isDragging ? "dragging" : ""} ${disabled ? "disabled" : ""}`}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      onClick={disabled ? undefined : handleClick}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".wav,.mp3,.webm,audio/*"
        onChange={handleFileInput}
        style={{ display: "none" }}
        disabled={disabled}
      />

      <div className="upload-icon">
        <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
          <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
          <polyline points="17 8 12 3 7 8" />
          <line x1="12" y1="3" x2="12" y2="15" />
        </svg>
      </div>

      {selectedFile ? (
        <div className="selected-file">
          <span className="file-name">{selectedFile.name}</span>
          <span className="file-size">
            ({(selectedFile.size / 1024).toFixed(1)} KB)
          </span>
        </div>
      ) : (
        <div className="upload-text">
          <p className="upload-primary">Drop audio file here or click to browse</p>
          <p className="upload-secondary">WAV, MP3, WebM • Max 50MB</p>
        </div>
      )}
    </div>
  );
}
