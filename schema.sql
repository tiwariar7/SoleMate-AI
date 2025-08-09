-- MySQL Schema for AnalogDots Shoe Recommendation System

-- Create database
CREATE DATABASE IF NOT EXISTS analogdots_recommender;
USE analogdots_recommender;

-- Users table
CREATE TABLE users (
    user_id VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INT,
    gender ENUM('Male', 'Female', 'Other'),
    location VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Shoes catalog table
CREATE TABLE shoes (
    shoe_id VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    type VARCHAR(50),
    brand VARCHAR(50),
    material VARCHAR(50),
    color VARCHAR(50),
    price DECIMAL(10,2),
    care_requirements TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- User interactions table
CREATE TABLE interactions (
    interaction_id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(10),
    shoe_id VARCHAR(10),
    interaction_type ENUM('view', 'purchase', 'clean', 'wear'),
    timestamp TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (shoe_id) REFERENCES shoes(shoe_id) ON DELETE CASCADE
);

-- Shoe recommendations table (for storing computed recommendations)
CREATE TABLE shoe_recommendations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(10),
    shoe_id VARCHAR(10),
    recommendation_score DECIMAL(5,4),
    recommendation_type ENUM('content_based', 'collaborative', 'hybrid'),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (shoe_id) REFERENCES shoes(shoe_id) ON DELETE CASCADE,
    INDEX idx_user_recommendations (user_id, recommendation_score DESC)
);

-- Care reminders table
CREATE TABLE care_reminders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(10),
    shoe_id VARCHAR(10),
    reminder_type VARCHAR(50),
    reminder_message TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (shoe_id) REFERENCES shoes(shoe_id) ON DELETE CASCADE
);

-- Replacement suggestions table
CREATE TABLE replacement_suggestions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(10),
    shoe_id VARCHAR(10),
    suggestion_reason VARCHAR(200),
    purchase_date DATE,
    days_since_purchase INT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (shoe_id) REFERENCES shoes(shoe_id) ON DELETE CASCADE
);

-- Create indexes for better performance
CREATE INDEX idx_interactions_user_id ON interactions(user_id);
CREATE INDEX idx_interactions_shoe_id ON interactions(shoe_id);
CREATE INDEX idx_interactions_type ON interactions(interaction_type);
CREATE INDEX idx_interactions_timestamp ON interactions(timestamp);
CREATE INDEX idx_shoes_type ON shoes(type);
CREATE INDEX idx_shoes_brand ON shoes(brand);
CREATE INDEX idx_shoes_material ON shoes(material);
CREATE INDEX idx_users_age ON users(age);
CREATE INDEX idx_users_gender ON users(gender);
