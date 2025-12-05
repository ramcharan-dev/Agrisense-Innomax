-- MySQL Database Setup Script for Smart Soil - AI Fertilizer Advisory System
-- Database: smart_soil
-- User: root, Password: 1234

-- Create database
CREATE DATABASE IF NOT EXISTS smart_soil 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- Use the database
USE smart_soil;

-- Users table with role-based access
CREATE TABLE IF NOT EXISTS users (
    user_id VARCHAR(36) PRIMARY KEY,
    phone VARCHAR(15) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    role ENUM('farmer', 'officer', 'admin') DEFAULT 'farmer' NOT NULL,
    language VARCHAR(10) DEFAULT 'te',
    -- Location details
    village VARCHAR(100),
    mandal VARCHAR(100),
    district VARCHAR(100) DEFAULT 'NTR',
    state VARCHAR(100) DEFAULT 'Andhra Pradesh',
    pincode VARCHAR(10),
    -- Officer specific fields
    officer_id VARCHAR(50),
    designation VARCHAR(100),
    department VARCHAR(100),
    jurisdiction_mandals TEXT,
    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_phone (phone),
    INDEX idx_role (role),
    INDEX idx_district (district),
    INDEX idx_mandal (mandal)
);

-- Fields table for farmer land parcels
CREATE TABLE IF NOT EXISTS fields (
    field_id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    field_name VARCHAR(100) NOT NULL,
    -- Location coordinates
    latitude DECIMAL(10,7),
    longitude DECIMAL(10,7),
    geometry TEXT,
    -- Area
    area_ha DECIMAL(10,2) NOT NULL,
    area_acres DECIMAL(10,2),
    -- Administrative location
    village VARCHAR(100) NOT NULL,
    mandal VARCHAR(100) NOT NULL,
    district VARCHAR(100) NOT NULL DEFAULT 'NTR',
    survey_number VARCHAR(50),
    -- Crop information
    current_crop VARCHAR(50),
    crop_variety VARCHAR(100),
    sowing_date DATE,
    expected_harvest_date DATE,
    irrigation_type ENUM('rainfed', 'canal', 'borewell', 'drip', 'sprinkler') DEFAULT 'rainfed',
    -- Farmer identification
    surya_number VARCHAR(20) COMMENT 'Surya/farmer identification number',
    aadhaar_linked BOOLEAN DEFAULT FALSE,
    -- Soil type
    soil_type ENUM('red_soil', 'black_soil', 'alluvial', 'laterite', 'sandy', 'clay', 'loamy') DEFAULT 'red_soil',
    -- Metadata
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user (user_id),
    INDEX idx_mandal (mandal),
    INDEX idx_crop (current_crop)
);

-- Soil Health Cards table
CREATE TABLE IF NOT EXISTS soil_health_cards (
    shc_id VARCHAR(36) PRIMARY KEY,
    field_id VARCHAR(36) NOT NULL,
    sample_date DATE NOT NULL,
    -- Macro nutrients (NPK)
    nitrogen DECIMAL(8,2) COMMENT 'N in kg/ha',
    phosphorus DECIMAL(8,2) COMMENT 'P in kg/ha',
    potassium DECIMAL(8,2) COMMENT 'K in kg/ha',
    -- Secondary nutrients
    sulphur DECIMAL(8,2),
    calcium DECIMAL(8,2),
    magnesium DECIMAL(8,2),
    -- Micro nutrients
    zinc DECIMAL(8,4) COMMENT 'Zn in ppm',
    iron DECIMAL(8,4) COMMENT 'Fe in ppm',
    manganese DECIMAL(8,4) COMMENT 'Mn in ppm',
    copper DECIMAL(8,4) COMMENT 'Cu in ppm',
    boron DECIMAL(8,4) COMMENT 'B in ppm',
    -- Soil properties
    ph DECIMAL(4,2),
    ec DECIMAL(6,3) COMMENT 'Electrical Conductivity in dS/m',
    organic_carbon DECIMAL(5,2) COMMENT 'OC in %',
    -- Status ratings
    n_status ENUM('low', 'medium', 'high') DEFAULT 'medium',
    p_status ENUM('low', 'medium', 'high') DEFAULT 'medium',
    k_status ENUM('low', 'medium', 'high') DEFAULT 'medium',
    -- Fertility index
    fertility_index DECIMAL(5,2),
    -- Metadata
    lab_name VARCHAR(100),
    sample_id VARCHAR(50),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (field_id) REFERENCES fields(field_id) ON DELETE CASCADE,
    INDEX idx_field (field_id),
    INDEX idx_sample_date (sample_date)
);

-- ZREAC Recommendations table (Zone Research Extension Advisory Council)
CREATE TABLE IF NOT EXISTS zreac_standards (
    zreac_id VARCHAR(36) PRIMARY KEY,
    agro_climatic_zone VARCHAR(100) NOT NULL,
    crop_name VARCHAR(50) NOT NULL,
    crop_variety VARCHAR(100),
    season ENUM('kharif', 'rabi', 'summer') NOT NULL,
    -- Recommended fertilizer doses (kg/ha)
    nitrogen_dose DECIMAL(8,2),
    phosphorus_dose DECIMAL(8,2),
    potassium_dose DECIMAL(8,2),
    -- Micro nutrients
    zinc_dose DECIMAL(8,4),
    boron_dose DECIMAL(8,4),
    -- Application schedule
    basal_n_percent DECIMAL(5,2) DEFAULT 50,
    first_top_n_percent DECIMAL(5,2) DEFAULT 25,
    second_top_n_percent DECIMAL(5,2) DEFAULT 25,
    -- Timing
    basal_application_days INT DEFAULT 0 COMMENT 'Days before/after sowing',
    first_top_dressing_days INT DEFAULT 21,
    second_top_dressing_days INT DEFAULT 45,
    -- Source
    research_station VARCHAR(100),
    university VARCHAR(100) DEFAULT 'Acharya N.G. Ranga Agricultural University',
    valid_from DATE,
    valid_to DATE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_zone_crop (agro_climatic_zone, crop_name),
    INDEX idx_season (season)
);

-- Fertilizer Recommendations table
CREATE TABLE IF NOT EXISTS fertilizer_recommendations (
    rec_id VARCHAR(36) PRIMARY KEY,
    field_id VARCHAR(36) NOT NULL,
    user_id VARCHAR(36) NOT NULL,
    -- Recommendation details
    crop_name VARCHAR(50) NOT NULL,
    season ENUM('kharif', 'rabi', 'summer') NOT NULL,
    recommendation_date DATE NOT NULL,
    -- Calculated doses (kg/ha)
    nitrogen_recommended DECIMAL(8,2),
    phosphorus_recommended DECIMAL(8,2),
    potassium_recommended DECIMAL(8,2),
    zinc_recommended DECIMAL(8,4),
    boron_recommended DECIMAL(8,4),
    -- Fertilizer products
    urea_kg DECIMAL(8,2),
    dap_kg DECIMAL(8,2),
    mop_kg DECIMAL(8,2),
    zinc_sulphate_kg DECIMAL(8,2),
    borax_kg DECIMAL(8,2),
    -- Application schedule JSON
    application_schedule TEXT,
    -- AI confidence
    confidence_score DECIMAL(5,2),
    model_version VARCHAR(20),
    -- Validation
    is_validated BOOLEAN DEFAULT FALSE,
    validated_by VARCHAR(36),
    validation_date DATE,
    farmer_feedback ENUM('positive', 'negative', 'neutral'),
    -- Status
    status ENUM('pending', 'applied', 'completed') DEFAULT 'pending',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (field_id) REFERENCES fields(field_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_field (field_id),
    INDEX idx_user (user_id),
    INDEX idx_date (recommendation_date)
);

-- Notifications table
CREATE TABLE IF NOT EXISTS notifications (
    notification_id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    message_telugu TEXT,
    notification_type ENUM('recommendation', 'weather_alert', 'reminder', 'system') DEFAULT 'system',
    is_read BOOLEAN DEFAULT FALSE,
    sent_via ENUM('app', 'sms', 'both') DEFAULT 'app',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user (user_id),
    INDEX idx_read (is_read)
);

-- Leaf Scans table for disease detection
CREATE TABLE IF NOT EXISTS leaf_scans (
    scan_id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    field_id VARCHAR(36),
    image_path VARCHAR(500) NOT NULL,
    crop_type VARCHAR(50),
    -- Detection results
    disease_detected VARCHAR(100),
    disease_confidence DECIMAL(5,2),
    crop_stage VARCHAR(50),
    stage_confidence DECIMAL(5,2),
    -- Recommendations
    treatment_recommendation TEXT,
    treatment_telugu TEXT,
    -- Metadata
    scan_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (field_id) REFERENCES fields(field_id) ON DELETE SET NULL,
    INDEX idx_user (user_id),
    INDEX idx_field (field_id)
);

-- Disease Detections table
CREATE TABLE IF NOT EXISTS disease_detections (
    detection_id VARCHAR(36) PRIMARY KEY,
    field_id VARCHAR(36) NOT NULL,
    scan_id VARCHAR(36),
    disease_name VARCHAR(100) NOT NULL,
    confidence DECIMAL(5,2),
    severity ENUM('low', 'medium', 'high', 'critical') DEFAULT 'medium',
    affected_area_percent DECIMAL(5,2),
    treatment_applied TEXT,
    detection_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (field_id) REFERENCES fields(field_id) ON DELETE CASCADE,
    INDEX idx_field (field_id)
);

-- Crop Stage Detections table
CREATE TABLE IF NOT EXISTS crop_stage_detections (
    detection_id VARCHAR(36) PRIMARY KEY,
    field_id VARCHAR(36) NOT NULL,
    crop_name VARCHAR(50) NOT NULL,
    growth_stage VARCHAR(50) NOT NULL,
    days_after_sowing INT,
    confidence DECIMAL(5,2),
    detection_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (field_id) REFERENCES fields(field_id) ON DELETE CASCADE,
    INDEX idx_field (field_id)
);

-- Alerts table
CREATE TABLE IF NOT EXISTS alerts (
    alert_id VARCHAR(36) PRIMARY KEY,
    alert_type ENUM('weather', 'pest', 'disease', 'fertilizer', 'irrigation') NOT NULL,
    severity ENUM('info', 'warning', 'critical') DEFAULT 'info',
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    message_telugu TEXT,
    target_mandals TEXT COMMENT 'Comma-separated mandal names',
    target_crops TEXT COMMENT 'Comma-separated crop names',
    valid_from DATETIME,
    valid_to DATETIME,
    created_by VARCHAR(36),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_type (alert_type),
    INDEX idx_validity (valid_from, valid_to)
);

-- Insert NTR District Mandals for reference
CREATE TABLE IF NOT EXISTS mandals (
    mandal_id INT AUTO_INCREMENT PRIMARY KEY,
    mandal_name VARCHAR(100) NOT NULL,
    mandal_name_telugu VARCHAR(100),
    district VARCHAR(100) DEFAULT 'NTR',
    agro_climatic_zone VARCHAR(100),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_mandal (mandal_name, district)
);

-- Insert sample mandals for NTR district
INSERT IGNORE INTO mandals (mandal_name, mandal_name_telugu, agro_climatic_zone) VALUES
('Vijayawada Rural', 'విజయవాడ రూరల్', 'Krishna Godavari Zone'),
('Vijayawada Urban', 'విజయవాడ అర్బన్', 'Krishna Godavari Zone'),
('Ibrahimpatnam', 'ఇబ్రహీంపట్నం', 'Krishna Godavari Zone'),
('Jaggayyapeta', 'జగ్గయ్యపేట', 'Krishna Godavari Zone'),
('Nandigama', 'నందిగామ', 'Krishna Godavari Zone'),
('Tiruvuru', 'తిరువూరు', 'Krishna Godavari Zone'),
('Mylavaram', 'మైలవరం', 'Krishna Godavari Zone'),
('Nuzvid', 'నూజివీడు', 'Krishna Godavari Zone'),
('Gampalagudem', 'గంపలగూడెం', 'Krishna Godavari Zone'),
('Vissannapeta', 'విస్సన్నపేట', 'Krishna Godavari Zone'),
('Reddigudem', 'రెడ్డిగూడెం', 'Krishna Godavari Zone'),
('Chandarlapadu', 'చందర్లపాడు', 'Krishna Godavari Zone'),
('Penuganchiprolu', 'పెనుగంచిప్రోలు', 'Krishna Godavari Zone'),
('Veerullapadu', 'వీరుల్లపాడు', 'Krishna Godavari Zone'),
('G. Konduru', 'జి. కొండూరు', 'Krishna Godavari Zone'),
('A. Konduru', 'ఎ. కొండూరు', 'Krishna Godavari Zone');

-- Insert sample ZREAC standards for common crops
INSERT IGNORE INTO zreac_standards (zreac_id, agro_climatic_zone, crop_name, crop_variety, season, nitrogen_dose, phosphorus_dose, potassium_dose, zinc_dose, research_station) VALUES
(UUID(), 'Krishna Godavari Zone', 'Rice', 'MTU 1010', 'kharif', 120, 60, 40, 25, 'RARS Maruteru'),
(UUID(), 'Krishna Godavari Zone', 'Rice', 'MTU 1010', 'rabi', 100, 50, 40, 20, 'RARS Maruteru'),
(UUID(), 'Krishna Godavari Zone', 'Rice', 'BPT 5204', 'kharif', 100, 50, 40, 20, 'RARS Maruteru'),
(UUID(), 'Krishna Godavari Zone', 'Maize', 'DHM 117', 'rabi', 200, 60, 50, 25, 'ARS Peddapuram'),
(UUID(), 'Krishna Godavari Zone', 'Cotton', 'Bunny BG II', 'kharif', 120, 60, 60, 25, 'RARS Lam'),
(UUID(), 'Krishna Godavari Zone', 'Groundnut', 'K6', 'rabi', 20, 40, 50, 25, 'ARS Kadiri'),
(UUID(), 'Krishna Godavari Zone', 'Blackgram', 'LBG 752', 'rabi', 20, 50, 0, 0, 'RARS Lam'),
(UUID(), 'Krishna Godavari Zone', 'Greengram', 'LGG 460', 'rabi', 20, 40, 0, 0, 'RARS Lam'),
(UUID(), 'Krishna Godavari Zone', 'Sugarcane', 'Co 86032', 'kharif', 280, 62.5, 120, 25, 'ARS Anakapalle'),
(UUID(), 'Krishna Godavari Zone', 'Chilli', 'LCA 334', 'rabi', 120, 60, 50, 25, 'HRS Lam');

-- Create view for farmer dashboard
CREATE OR REPLACE VIEW farmer_dashboard_view AS
SELECT 
    u.user_id,
    u.name,
    u.phone,
    u.village,
    u.mandal,
    u.district,
    COUNT(DISTINCT f.field_id) as total_fields,
    SUM(f.area_ha) as total_area_ha,
    COUNT(DISTINCT fr.rec_id) as total_recommendations,
    COUNT(DISTINCT CASE WHEN fr.farmer_feedback = 'positive' THEN fr.rec_id END) as positive_feedback_count
FROM users u
LEFT JOIN fields f ON u.user_id = f.user_id
LEFT JOIN fertilizer_recommendations fr ON f.field_id = fr.field_id
WHERE u.role = 'farmer'
GROUP BY u.user_id;

-- Create view for officer dashboard
CREATE OR REPLACE VIEW officer_dashboard_view AS
SELECT 
    m.mandal_name,
    COUNT(DISTINCT u.user_id) as total_farmers,
    COUNT(DISTINCT f.field_id) as total_fields,
    SUM(f.area_ha) as total_area_ha,
    COUNT(DISTINCT fr.rec_id) as total_recommendations,
    COUNT(DISTINCT CASE WHEN fr.farmer_feedback = 'positive' THEN fr.rec_id END) as positive_validations,
    COUNT(DISTINCT CASE WHEN fr.farmer_feedback IS NOT NULL THEN fr.rec_id END) as total_validations
FROM mandals m
LEFT JOIN users u ON u.mandal = m.mandal_name AND u.role = 'farmer'
LEFT JOIN fields f ON u.user_id = f.user_id
LEFT JOIN fertilizer_recommendations fr ON f.field_id = fr.field_id
GROUP BY m.mandal_name;

-- Show tables
SHOW TABLES;

-- Success message
SELECT 'Smart Soil Database Setup Complete!' as status;


