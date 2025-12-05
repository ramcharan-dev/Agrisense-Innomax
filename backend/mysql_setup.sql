
-- MySQL Database Setup Script for Fertilizer Advisory System
-- Run this script in MySQL to create the database and user

-- Create database
CREATE DATABASE IF NOT EXISTS fertilizer_db 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- Create user (optional - you can use existing user)
CREATE USER IF NOT EXISTS 'fertilizer_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON fertilizer_db.* TO 'fertilizer_user'@'localhost';
FLUSH PRIVILEGES;

-- Use the database
USE fertilizer_db;

-- Note: Tables will be created automatically by SQLAlchemy when you run the application
-- Or you can create them manually using the SQLAlchemy models

-- Example manual table creation (optional):
-- Users table
CREATE TABLE IF NOT EXISTS users (
    user_id VARCHAR(36) PRIMARY KEY,
    phone VARCHAR(15) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    role ENUM('farmer', 'officer', 'admin') DEFAULT 'farmer' NOT NULL,
    language VARCHAR(10) DEFAULT 'te',
    village VARCHAR(100),
    mandal VARCHAR(100),
    district VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Fields table
CREATE TABLE IF NOT EXISTS fields (
    field_id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    field_name VARCHAR(100) NOT NULL,
    latitude DECIMAL(10,7),
    longitude DECIMAL(10,7),
    area_ha DECIMAL(10,2) NOT NULL,
    village VARCHAR(100) NOT NULL,
    mandal VARCHAR(100) NOT NULL,
    district VARCHAR(100) NOT NULL,
    current_crop VARCHAR(50),
    sowing_date DATE,
    expected_harvest_date DATE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- Add more tables as needed...

-- Show created tables
SHOW TABLES;
