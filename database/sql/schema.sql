-- =====================================================
-- Market Discovery Engine
-- Database Schema v1
-- =====================================================

CREATE TABLE IF NOT EXISTS dataset (

    dataset_id INTEGER PRIMARY KEY,

    symbol TEXT NOT NULL,

    timeframe TEXT NOT NULL,

    source TEXT NOT NULL,

    timezone TEXT NOT NULL,

    first_bar TIMESTAMP,

    last_bar TIMESTAMP,

    row_count BIGINT DEFAULT 0,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

);

CREATE TABLE IF NOT EXISTS price_bar (

    symbol TEXT NOT NULL,

    timeframe TEXT NOT NULL,

    timestamp TIMESTAMP NOT NULL,

    open DOUBLE NOT NULL,

    high DOUBLE NOT NULL,

    low DOUBLE NOT NULL,

    close DOUBLE NOT NULL,

    volume DOUBLE,

    source TEXT NOT NULL,

    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

);

CREATE TABLE IF NOT EXISTS research_run (

    run_id BIGINT,

    rq_id TEXT,

    module TEXT,

    started_at TIMESTAMP,

    finished_at TIMESTAMP,

    status TEXT,

    notes TEXT

);
