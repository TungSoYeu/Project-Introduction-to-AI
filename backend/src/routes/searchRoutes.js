const express = require("express");
const fs = require("fs");
const upload = require("../middleware/upload");
const { analyzeAudio, getSongs } = require("../services/aiService");

const router = express.Router();

/**
 * POST /api/search
 * Upload audio file and find matching songs.
 */
router.post("/search", upload.single("audio"), async (req, res) => {
  if (!req.file) {
    return res.status(400).json({ error: "No audio file uploaded" });
  }

  const filePath = req.file.path;

  try {
    console.log(`[Search] Processing: ${req.file.originalname} (${req.file.size} bytes)`);

    // Get source indicator (record or upload) from request body
    const source = req.body.source || "record";

    // Forward to AI service
    const result = await analyzeAudio(filePath, source);

    console.log(`[Search] Completed in ${result.processingTime}s`);

    return res.json(result);
  } catch (error) {
    console.error(`[Search] Error: ${error.message}`);
    const statusCode = error.status || 500;
    return res.status(statusCode).json({ error: error.message });
  } finally {
    // Clean up temp file
    try {
      if (fs.existsSync(filePath)) {
        fs.unlinkSync(filePath);
      }
    } catch (cleanupErr) {
      console.error(`[Search] Cleanup error: ${cleanupErr.message}`);
    }
  }
});

/**
 * GET /api/songs
 * List all songs in the database.
 */
router.get("/songs", async (req, res) => {
  try {
    const result = await getSongs();
    return res.json(result);
  } catch (error) {
    return res.status(500).json({ error: error.message });
  }
});

module.exports = router;
