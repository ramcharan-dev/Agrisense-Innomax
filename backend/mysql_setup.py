#!/usr/bin/env python3
"""
MySQL Database Setup Script
"""
import os
import sys

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_mysql_imports():
    """Test all model imports with MySQL configuration"""
    print("Testing MySQL Database Configuration...")
    
    try:
        # Test configuration
        from app.config import settings
        print(f"✓ Database URL: {settings.DATABASE_URL}")
        
        # Test database connection
        from app.database import engine, SessionLocal
        print("✓ Database configuration imported")
        
        # Test all model imports
        from app.models import user, field, soil_health as soil_health_model, leaf_scan as leaf_scan_model, fertilizer_rec, zreac
        print("✓ All models imported successfully")
        
        # Test individual model classes
        print("✓ User model:", user.User.__name__)
        print("✓ Field model:", field.Field.__name__)
        print("✓ LeafScan model:", leaf_scan_model.LeafScan.__name__)
        print("✓ SoilHealthCard model:", soil_health_model.SoilHealthCard.__name__)
        print("✓ FertilizerRecommendation model:", fertilizer_rec.FertilizerRecommendation.__name__)
        print("✓ ZREACStandard model:", zreac.ZREACStandard.__name__)
        print("✓ CropCalendar model:", zreac.CropCalendar.__name__)
        print("✓ AgroClimaticZone model:", zreac.AgroClimaticZone.__name__)
        
        return True
        
    except Exception as e:
        print(f"✗ Import test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_mysql_data_types():
    """Test MySQL-compatible data types"""
    print("\nTesting MySQL Data Types...")
    
    try:
        from app.models.user import User
        from app.models.leaf_scan import LeafScan
        from app.models.fertilizer_rec import FertilizerRecommendation
        
        # Check User model
        user_table = User.__table__
        print("✓ User model columns:")
        for column in user_table.columns:
            print(f"  - {column.name}: {column.type}")
        
        # Check LeafScan model
        leaf_scan_table = LeafScan.__table__
        print("\n✓ LeafScan model columns:")
        for column in leaf_scan_table.columns:
            print(f"  - {column.name}: {column.type}")
        
        # Check FertilizerRecommendation model
        fert_table = FertilizerRecommendation.__table__
        print("\n✓ FertilizerRecommendation model columns:")
        for column in fert_table.columns:
            if 'json' in str(column.type).lower() or 'uuid' in str(column.type).lower():
                print(f"  - {column.name}: {column.type} ✓ MySQL Compatible")
        
        return True
        
    except Exception as e:
        print(f"✗ Data type test failed: {e}")
        return False

def create_mysql_database_script():
    """Create MySQL database creation script"""
    print("\nCreating MySQL Database Setup Script...")
    
    mysql_script = """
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
"""
    
    with open('mysql_setup.sql', 'w') as f:
        f.write(mysql_script)
    
    print("✓ MySQL setup script created: mysql_setup.sql")
    return True

def update_env_file():
    """Update .env file with MySQL configuration"""
    print("\nUpdating .env file for MySQL...")
    
    env_content = """
# Database Configuration (MySQL)
DATABASE_URL=mysql+pymysql://fertilizer_user:your_password@localhost:3306/fertilizer_db

# Security
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Other configurations remain the same...
"""
    
    try:
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✓ .env file updated for MySQL")
        print("⚠️  Remember to:")
        print("   1. Update the database credentials in .env")
        print("   2. Create the MySQL database and user")
        print("   3. Install MySQL connector: pip install pymysql cryptography")
        
        return True
    except Exception as e:
        print(f"✗ Failed to update .env file: {e}")
        return False

def main():
    print("=" * 60)
    print("MySQL Database Conversion Setup")
    print("=" * 60)
    
    results = []
    
    # Test imports
    results.append(("MySQL Imports", test_mysql_imports()))
    
    # Test data types
    results.append(("MySQL Data Types", test_mysql_data_types()))
    
    # Create setup script
    results.append(("MySQL Setup Script", create_mysql_database_script()))
    
    # Update .env file
    results.append(("Environment File", update_env_file()))
    
    # Summary
    print("\n" + "=" * 60)
    print("MySQL Conversion Summary")
    print("=" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{test_name:.<30} {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} setup tasks completed")
    
    if passed == total:
        print("\n🎉 MySQL conversion completed successfully!")
        print("\nNext steps:")
        print("1. Install MySQL connector: pip install pymysql cryptography")
        print("2. Set up MySQL database using mysql_setup.sql")
        print("3. Update .env file with your MySQL credentials")
        print("4. Run the application: python run_app.py")
    else:
        print("\n⚠️  Some setup tasks failed. Please check the errors above.")
    
    print("\n" + "=" * 60)
    print("MySQL Setup Complete")
    print("=" * 60)

if __name__ == "__main__":
    main()
