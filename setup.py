#!/usr/bin/env python3
"""
Setup script for AnalogDots Shoe Recommendation System
"""

import os
import sys
import subprocess
import mysql.connector
from config import DB_CONFIG

def install_dependencies():
    """Install required Python packages"""
    print("Installing Python dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install dependencies: {e}")
        return False

def create_database():
    """Create MySQL database and tables"""
    print("Setting up MySQL database...")
    
    try:
        # Connect to MySQL server (without specifying database)
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            port=DB_CONFIG['port']
        )
        
        cursor = connection.cursor()
        
        # Read and execute schema.sql
        with open('schema.sql', 'r') as file:
            schema_content = file.read()
        
        # Split by semicolon and execute each statement
        statements = schema_content.split(';')
        for statement in statements:
            statement = statement.strip()
            if statement:
                cursor.execute(statement)
        
        connection.commit()
        cursor.close()
        connection.close()
        
        print("✓ Database and tables created successfully")
        return True
        
    except mysql.connector.Error as e:
        print(f"✗ Failed to create database: {e}")
        print("Please make sure MySQL is running and the credentials are correct.")
        return False

def check_database_connection():
    """Test database connection"""
    print("Testing database connection...")
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        cursor.close()
        connection.close()
        print("✓ Database connection successful")
        return True
    except mysql.connector.Error as e:
        print(f"✗ Database connection failed: {e}")
        return False

def create_env_file():
    """Create .env file with default configuration"""
    env_content = """# Database Configuration
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=
DB_NAME=analogdots_recommender
DB_PORT=3306

# Recommendation System Settings
TOP_N_RECOMMENDATIONS=5
SIMILARITY_THRESHOLD=0.1
CONTENT_WEIGHT=0.7
COLLABORATIVE_WEIGHT=0.3

# Care Reminder Settings
VIEW_THRESHOLD=2
DAYS_BETWEEN_REMINDERS=30

# Replacement Suggestion Settings
MIN_DAYS_OLD=180
MAX_PRICE_THRESHOLD=1500
USAGE_FREQUENCY_THRESHOLD=5
"""
    
    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✓ Created .env file with default configuration")
        print("  Please update the database credentials in .env file")
    else:
        print("✓ .env file already exists")

def main():
    """Main setup function"""
    print("=" * 50)
    print("AnalogDots Shoe Recommendation System Setup")
    print("=" * 50)
    
    # Step 1: Install dependencies
    if not install_dependencies():
        print("Setup failed at dependency installation step.")
        return False
    
    # Step 2: Create .env file
    create_env_file()
    
    # Step 3: Create database
    if not create_database():
        print("Setup failed at database creation step.")
        return False
    
    # Step 4: Test connection
    if not check_database_connection():
        print("Setup failed at connection test step.")
        return False
    
    print("\n" + "=" * 50)
    print("✓ Setup completed successfully!")
    print("=" * 50)
    print("\nNext steps:")
    print("1. Update database credentials in .env file if needed")
    print("2. Run 'python main.py' to start the recommendation system")
    print("3. Check the logs for any issues")
    
    return True

if __name__ == "__main__":
    main() 