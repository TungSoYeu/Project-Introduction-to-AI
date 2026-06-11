const axios = require("axios");
const FormData = require("form-data");
const fs = require("fs");
const path = require("path");

const AI_SERVICE_URL = process.env.AI_SERVICE_URL || "http://localhost:5000";

/**
 * Send audio file to the AI microservice for analysis.
 * @param {string} filePath - Absolute path to the audio file
 * @param {string} source - Source type: "record" or "upload"
 * @returns {Promise<object>} - Analysis results from AI service
 */
async function analyzeAudio(filePath, source = "record") {
  const form = new FormData();
  form.append("audio", fs.createReadStream(filePath), {
    filename: path.basename(filePath),
    contentType: "audio/wav",
  });
  form.append("source", source);

  try {
    const response = await axios.post(`${AI_SERVICE_URL}/analyze`, form, {
      headers: form.getHeaders(),
      timeout: 300000, // 5 minutes timeout
      maxContentLength: 50 * 1024 * 1024,
    });

    return response.data;
  } catch (error) {
    if (error.response) {
      // AI service returned an error
      const err = new Error(error.response.data.error || "AI service error");
      err.status = error.response.status;
      throw err;
    } else if (error.code === "ECONNREFUSED") {
      const err = new Error("AI service is not running. Please start the Python service.");
      err.status = 502;
      throw err;
    } else {
      const err = new Error(`AI service request failed: ${error.message}`);
      err.status = 500;
      throw err;
    }
  }
}

/**
 * Get list of songs from AI service.
 * @returns {Promise<object>} - Song list
 */
async function getSongs() {
  try {
    const response = await axios.get(`${AI_SERVICE_URL}/songs`, {
      timeout: 5000,
    });
    return response.data;
  } catch (error) {
    throw new Error("Failed to fetch songs from AI service");
  }
}

/**
 * Check AI service health.
 * @returns {Promise<object>} - Health status
 */
async function checkHealth() {
  try {
    const response = await axios.get(`${AI_SERVICE_URL}/health`, {
      timeout: 3000,
    });
    return response.data;
  } catch (error) {
    return { status: "down", error: error.message };
  }
}

module.exports = { analyzeAudio, getSongs, checkHealth };
