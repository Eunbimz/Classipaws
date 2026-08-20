-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(36) PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    name VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- Index on email for fast user authentication lookups
CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email ON users (email);

-- Create prediction_history table
CREATE TABLE IF NOT EXISTS prediction_history (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    image_url VARCHAR(1024) NOT NULL,
    predicted_breed VARCHAR(100) NOT NULL,
    species VARCHAR(10) NOT NULL,
    confidence_score DOUBLE PRECISION NOT NULL,
    top_predictions JSONB NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT fk_prediction_history_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

-- Index on user_id for faster prediction history retrieval per user
CREATE INDEX IF NOT EXISTS idx_prediction_history_user_id ON prediction_history (user_id);

-- Compound index on (user_id, created_at DESC) to optimize reverse-chronological history querying
CREATE INDEX IF NOT EXISTS idx_prediction_history_user_created ON prediction_history (user_id, created_at DESC);
