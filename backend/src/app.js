require("dotenv").config();
const express = require("express");
const cors = require("cors");
const searchRoutes = require("./routes/searchRoutes");
const { checkHealth } = require("./services/aiService");

const app = express();
const PORT = process.env.PORT || 3000;

// ─── Middleware ──────────────────────────────────────────────────
app.use(cors({
  origin: process.env.FRONTEND_URL || "http://localhost:5173",
  methods: ["GET", "POST"],
}));
app.use(express.json());

// ─── Routes ─────────────────────────────────────────────────────
app.use("/api", searchRoutes);

// Health check
app.get("/health", async (req, res) => {
  const aiStatus = await checkHealth();
  res.json({
    status: "ok",
    service: "QBH Backend API Gateway",
    aiService: aiStatus,
  });
});

// ─── Error Handling ─────────────────────────────────────────────
app.use((err, req, res, next) => {
  console.error(`[Error] ${err.message}`);

  if (err.code === "LIMIT_FILE_SIZE") {
    return res.status(413).json({ error: "File too large. Maximum size is 10MB." });
  }

  if (err.message && err.message.includes("Invalid file type")) {
    return res.status(400).json({ error: err.message });
  }

  res.status(500).json({ error: "Internal server error" });
});

// ─── Start Server ───────────────────────────────────────────────
app.listen(PORT, () => {
  console.log(`[QBH Backend] Running on http://localhost:${PORT}`);
  console.log(`[QBH Backend] AI Service: ${process.env.AI_SERVICE_URL || "http://localhost:5000"}`);
});
