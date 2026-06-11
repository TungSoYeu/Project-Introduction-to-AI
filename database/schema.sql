-- =============================================
-- QBH Database Schema (PostgreSQL)
-- =============================================

-- Drop existing tables to ensure clean schema
DROP TABLE IF EXISTS search_logs CASCADE;
DROP TABLE IF EXISTS songs CASCADE;

-- Songs table: stores song metadata
CREATE TABLE songs (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    artist VARCHAR(255) DEFAULT 'Unknown',
    lyrics TEXT,
    duration_seconds FLOAT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);


-- Search logs: track queries for analytics
CREATE TABLE search_logs (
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
-- INSERT INTO songs (name, artist, midi_filename)
-- VALUES ('Happy Birthday', 'Traditional', 'happy_birthday.mid');
