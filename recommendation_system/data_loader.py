import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from .databaseManager import DatabaseManager
from .config import DATA_PATHS
import logging

logger = logging.getLogger(__name__)

class DataLoader:
    def __init__(self):
        self.users_df = None
        self.shoes_df = None
        self.interactions_df = None
        self.db_manager = DatabaseManager()
    
    def load_csv_data(self):
        """Load data from CSV files"""
        try:
            logger.info("Loading CSV data...")
            
            # Load users data
            self.users_df = pd.read_csv(DATA_PATHS['users'])
            logger.info(f"Loaded {len(self.users_df)} users")
            
            # Load shoes data
            self.shoes_df = pd.read_csv(DATA_PATHS['shoes'])
            logger.info(f"Loaded {len(self.shoes_df)} shoes")
            
            # Load interactions data
            self.interactions_df = pd.read_csv(DATA_PATHS['interactions'])
            logger.info(f"Loaded {len(self.interactions_df)} interactions")
            
            return True
        except Exception as e:
            logger.error(f"Error loading CSV data: {e}")
            return False
    
    def process_shoes_data(self):
        """Process and enhance shoes data"""
        if self.shoes_df is None:
            logger.error("Shoes data not loaded")
            return False
        
        try:
            # Add care requirements based on material and type
            care_tips = {
                "leather": "Use leather conditioner monthly, avoid water exposure",
                "canvas": "Clean with mild soap, air dry, avoid machine washing",
                "synthetic": "Wipe with damp cloth, use specialized cleaner",
                "mesh": "Hand wash gently, air dry, avoid direct heat",
                "rubber": "Clean with soap and water, air dry completely"
            }
            
            def get_care_requirements(row):
                material = row['material'].lower()
                for key, tip in care_tips.items():
                    if key in material:
                        return tip
                return "Clean with mild soap and air dry"
            
            self.shoes_df['care_requirements'] = self.shoes_df.apply(get_care_requirements, axis=1)
            
            # Ensure all required columns exist
            required_columns = ['shoe_id', 'name', 'type', 'brand', 'material', 'color', 'price', 'care_requirements']
            for col in required_columns:
                if col not in self.shoes_df.columns:
                    self.shoes_df[col] = ''
            
            logger.info("Shoes data processed successfully")
            return True
        except Exception as e:
            logger.error(f"Error processing shoes data: {e}")
            return False
    
    def process_interactions_data(self):
        """Process and enhance interactions data"""
        if self.interactions_df is None:
            logger.error("Interactions data not loaded")
            return False
        
        try:
            # Convert timestamp to datetime
            self.interactions_df['timestamp'] = pd.to_datetime(self.interactions_df['timestamp'])
            
            # Add random past dates for purchases (if not already present)
            purchase_mask = self.interactions_df['interaction_type'] == 'purchase'
            if purchase_mask.any():
                # Generate random past dates for purchases
                def random_past_date():
                    days_ago = random.randint(180, 365)  # 6 months to 1 year ago
                    return datetime.now() - timedelta(days=days_ago)
                
                self.interactions_df.loc[purchase_mask, 'timestamp'] = [
                    random_past_date() for _ in range(purchase_mask.sum())
                ]
            
            logger.info("Interactions data processed successfully")
            return True
        except Exception as e:
            logger.error(f"Error processing interactions data: {e}")
            return False
    
    def load_to_database(self):
        """Load processed data into MySQL database"""
        if not self.db_manager.connect():
            logger.error("Failed to connect to database")
            return False
        
        try:
            # Load users
            if self.users_df is not None:
                self.db_manager.insert_dataframe(self.users_df, 'users', if_exists='replace')
                logger.info(f"Loaded {len(self.users_df)} users to database")
            
            # Load shoes
            if self.shoes_df is not None:
                self.db_manager.insert_dataframe(self.shoes_df, 'shoes', if_exists='replace')
                logger.info(f"Loaded {len(self.shoes_df)} shoes to database")
            
            # Load interactions
            if self.interactions_df is not None:
                self.db_manager.insert_dataframe(self.interactions_df, 'interactions', if_exists='replace')
                logger.info(f"Loaded {len(self.interactions_df)} interactions to database")
            
            return True
        except Exception as e:
            logger.error(f"Error loading data to database: {e}")
            return False
        finally:
            self.db_manager.disconnect()
    
    def get_data_from_database(self):
        """Retrieve data from MySQL database"""
        if not self.db_manager.connect():
            logger.error("Failed to connect to database")
            return False
        
        try:
            self.users_df = self.db_manager.read_table('users')
            self.shoes_df = self.db_manager.read_table('shoes')
            self.interactions_df = self.db_manager.read_table('interactions')
            
            logger.info("Data loaded from database successfully")
            return True
        except Exception as e:
            logger.error(f"Error loading data from database: {e}")
            return False
        finally:
            self.db_manager.disconnect()
    
    def run_full_loading_process(self):
        """Run the complete data loading process"""
        logger.info("Starting full data loading process...")
        
        # Load CSV data
        if not self.load_csv_data():
            return False
        
        # Process data
        if not self.process_shoes_data():
            return False
        
        if not self.process_interactions_data():
            return False
        
        # Load to database
        if not self.load_to_database():
            return False
        
        logger.info("Full data loading process completed successfully")
        return True

# Example usage
if __name__ == "__main__":
    loader = DataLoader()
    loader.run_full_loading_process() 