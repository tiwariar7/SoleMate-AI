import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'analogdots_recommender'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'charset': 'utf8mb4'
}

# Database connection string for SQLAlchemy
DATABASE_URL = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"

# Recommendation system settings
RECOMMENDATION_SETTINGS = {
    'top_n_recommendations': 5,
    'similarity_threshold': 0.1,
    'content_weight': 0.7,
    'collaborative_weight': 0.3
}

# Care reminder settings
CARE_SETTINGS = {
    'view_threshold': 2,  # Number of views before suggesting care
    'days_between_reminders': 30
}

# Replacement suggestion settings
REPLACEMENT_SETTINGS = {
    'min_days_old': 180,  # 6 months
    'max_price_threshold': 1500,  # Price threshold for replacement
    'usage_frequency_threshold': 5  # Minimum interactions to consider replacement
}

# File paths
DATA_PATHS = {
    'users': 'Data/user_profiles.csv',
    'shoes': 'Data/shoe_catalog.csv',
    'interactions': 'Data/user_interactions.csv'
} 