import axios from "axios";

const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:3000";

const api = axios.create({
  baseURL: API_BASE,
  timeout: 30000,
});

/**
 * Upload audio blob and search for matching songs.
 * @param {Blob} audioBlob - WAV audio blob
 * @param {string} filename - Original filename
 * @returns {Promise<object>} - Search results
 */
export async function searchByAudio(audioBlob, filename = "recording.wav") {
  const formData = new FormData();
  formData.append("audio", audioBlob, filename);

  const response = await api.post("/api/search", formData);

  return response.data;
}

/**
 * Get list of all songs in the database.
 * @returns {Promise<object>} - Song list
 */
export async function getSongList() {
  const response = await api.get("/api/songs");
  return response.data;
}

/**
 * Check backend health.
 * @returns {Promise<object>} - Health status
 */
export async function checkHealth() {
  const response = await api.get("/health");
  return response.data;
}

export default api;
