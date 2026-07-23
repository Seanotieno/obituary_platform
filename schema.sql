-- schema.sql
-- Creates the obituary_platform database structure.
-- Run with: sqlite3 obituary_platform.db < schema.sql

CREATE TABLE IF NOT EXISTS obituaries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    date_of_birth DATE NOT NULL,
    date_of_death DATE NOT NULL,
    content TEXT NOT NULL,
    author VARCHAR(100) NOT NULL,
    submission_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    slug VARCHAR(255) UNIQUE NOT NULL
);

-- Index on slug since it's what we look up on the detail page (SEO-friendly URLs)
CREATE INDEX IF NOT EXISTS idx_obituaries_slug ON obituaries(slug);
