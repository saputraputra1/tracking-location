-- Drop tables if they already exist to ensure a clean setup
DROP TABLE IF EXISTS links;
DROP TABLE IF EXISTS clicks;

-- Table to store the link mappings
CREATE TABLE links (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    custom_id TEXT NOT NULL UNIQUE,
    target_url TEXT NOT NULL
);

-- Table to store click tracking information
CREATE TABLE clicks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    link_id INTEGER NOT NULL,
    clicked_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ip_address TEXT NOT NULL,
    user_agent TEXT,
    FOREIGN KEY (link_id) REFERENCES links (id)
);
