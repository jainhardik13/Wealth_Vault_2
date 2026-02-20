-- =====================================================
-- Portfolio Tracker Database Schema
-- =====================================================
-- This schema supports both SQLite and PostgreSQL
-- =====================================================

-- Users Table
-- Stores authentication and Zerodha connection data
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,  -- Use SERIAL for Postgres
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Zerodha Integration (nullable - only if user connects)
    zerodha_user_id VARCHAR(100),
    zerodha_access_token TEXT,
    zerodha_token_created_at TIMESTAMP,

    -- Metadata
    last_login TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Manual Holdings Table
-- User's manually added stock holdings
CREATE TABLE IF NOT EXISTS manual_holdings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,  -- Use SERIAL for Postgres
    user_id INTEGER NOT NULL,

    -- Stock Information
    symbol VARCHAR(50) NOT NULL,           -- e.g., 'RELIANCE', 'TCS'
    quantity DECIMAL(15, 4) NOT NULL,      -- Number of shares
    buy_price DECIMAL(15, 2) NOT NULL,     -- Price per share
    buy_date DATE NOT NULL,                -- Purchase date for XIRR

    -- Optional metadata
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Watchlist Table
-- Stocks user wants to monitor
CREATE TABLE IF NOT EXISTS watchlist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,  -- Use SERIAL for Postgres
    user_id INTEGER NOT NULL,
    symbol VARCHAR(50) NOT NULL,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Prevent duplicate watchlist entries
    UNIQUE(user_id, symbol),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Zerodha Holdings Cache (Optional - for performance)
-- Caches Zerodha API response to reduce API calls
CREATE TABLE IF NOT EXISTS zerodha_holdings_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,  -- Use SERIAL for Postgres
    user_id INTEGER NOT NULL UNIQUE,
    cached_data TEXT NOT NULL,              -- JSON string
    last_synced_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Portfolio Metrics Cache (Optional - for performance)
-- Caches calculated metrics (P/L, XIRR)
CREATE TABLE IF NOT EXISTS portfolio_metrics_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,  -- Use SERIAL for Postgres
    user_id INTEGER NOT NULL UNIQUE,
    metrics_data TEXT NOT NULL,             -- JSON string
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Indexes for Performance
CREATE INDEX IF NOT EXISTS idx_manual_holdings_user ON manual_holdings(user_id);
CREATE INDEX IF NOT EXISTS idx_watchlist_user ON watchlist(user_id);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_zerodha_id ON users(zerodha_user_id);

-- =====================================================
-- Notes on SQLite vs PostgreSQL
-- =====================================================
-- SQLite:
--   - Use INTEGER PRIMARY KEY AUTOINCREMENT
--   - BOOLEAN stored as INTEGER (0/1)
--   - Good for development and small deployments
--   - File-based, zero configuration
--
-- PostgreSQL Migration:
--   - Change AUTOINCREMENT to SERIAL
--   - Native BOOLEAN support
--   - Better for production with concurrent users
--   - Free tier available on Render
-- =====================================================