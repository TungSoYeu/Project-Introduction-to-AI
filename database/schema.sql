-- =============================================
-- QBH Database Schema (PostgreSQL)
-- =============================================

-- Songs table: stores song metadata and pre-computed pitch contours
CREATE TABLE IF NOT EXISTS songs (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    artist VARCHAR(255) DEFAULT 'Unknown',
    midi_filename VARCHAR(255),
    pitch_contour FLOAT[] NOT NULL,       -- Pre-computed normalized pitch array
    chroma_contour FLOAT[][] DEFAULT NULL, -- Pre-computed 12×N chromagram for polyphonic matching
    contour_length INTEGER GENERATED ALWAYS AS (array_length(pitch_contour, 1)) STORED,
    duration_seconds FLOAT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Search logs: track queries for analytics
CREATE TABLE IF NOT EXISTS search_logs (
    id SERIAL PRIMARY KEY,
    query_duration_seconds FLOAT,
    query_contour_length INTEGER,
    top_result_id INTEGER REFERENCES songs(id) ON DELETE SET NULL,
    top_result_name VARCHAR(255),
    top_distance FLOAT,
    top_confidence FLOAT,
    results_count INTEGER,
    processing_time_ms INTEGER,
    source VARCHAR(20) DEFAULT 'record',  -- 'record' or 'upload'
    searched_at TIMESTAMP DEFAULT NOW()
);

-- Index for faster song lookups
CREATE INDEX IF NOT EXISTS idx_songs_name ON songs(name);

-- =============================================
-- Sample Data (will be replaced by seed.py)
-- =============================================
-- INSERT INTO songs (name, artist, midi_filename, pitch_contour)
-- VALUES ('Happy Birthday', 'Traditional', 'happy_birthday.mid', ARRAY[...]);
