import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from .databaseManager import DatabaseManager
from .config import CARE_SETTINGS, REPLACEMENT_SETTINGS
import logging

logger = logging.getLogger(__name__)

class PersonalizedServices:
    def __init__(self):
        self.shoes_df = None
        self.interactions_df = None
        self.users_df = None
        self.db_manager = DatabaseManager()
        
        # Care tips based on shoe characteristics
        self.care_tips = {
            "leather": "Use leather conditioner once a month and avoid water exposure.",
            "canvas": "Clean with mild soap and air dry, avoid machine washing.",
            "synthetic": "Wipe with a damp cloth and use specialized cleaner.",
            "mesh": "Hand wash gently and air dry, avoid direct heat.",
            "rubber": "Clean with soap and water and air dry completely.",
            "sports": "Air-dry after use and clean with a soft brush.",
            "casual": "Wipe with a damp cloth and avoid machine washing.",
            "formal": "Polish regularly and store in a dust bag.",
            "sneakers": "Use sneaker cleaner and avoid direct sunlight.",
            "boots": "Use waterproof spray and remove dirt after each use.",
            "running": "Clean after each use and air dry properly."
        }
    
    def load_data(self):
        """Load data from database"""
        if not self.db_manager.connect():
            logger.error("Failed to connect to database")
            return False
        
        try:
            self.shoes_df = self.db_manager.read_table('shoes')
            self.interactions_df = self.db_manager.read_table('interactions')
            self.users_df = self.db_manager.read_table('users')
            
            logger.info("Data loaded successfully for personalized services")
            return True
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            return False
        finally:
            self.db_manager.disconnect()
    
    def generate_care_reminders(self, user_id):
        """Generate care reminders for user's shoes"""
        if self.interactions_df is None or self.shoes_df is None:
            logger.error("Data not loaded")
            return []
        
        try:
            # Get user's purchased shoes
            user_purchases = self.interactions_df[
                (self.interactions_df['user_id'] == user_id) &
                (self.interactions_df['interaction_type'] == 'purchase')
            ]
            
            if user_purchases.empty:
                return ["No purchases found for this user."]
            
            reminders = []
            
            for _, purchase in user_purchases.iterrows():
                shoe_id = purchase['shoe_id']
                shoe_info = self.shoes_df[self.shoes_df['shoe_id'] == shoe_id]
                
                if shoe_info.empty:
                    continue
                
                shoe_row = shoe_info.iloc[0]
                shoe_type = shoe_row['type'].lower()
                shoe_material = shoe_row['material'].lower()
                
                # Generate care tip based on shoe characteristics
                care_tip = self._get_care_tip(shoe_type, shoe_material)
                
                reminders.append({
                    'shoe_id': shoe_id,
                    'shoe_name': shoe_row['name'],
                    'care_tip': care_tip,
                    'material': shoe_row['material'],
                    'type': shoe_row['type']
                })
            
            return reminders
        except Exception as e:
            logger.error(f"Error generating care reminders: {e}")
            return []
    
    def _get_care_tip(self, shoe_type, shoe_material):
        """Get appropriate care tip based on shoe type and material"""
        # Check material-specific tips first
        for material, tip in self.care_tips.items():
            if material in shoe_material:
                return tip
        
        # Check type-specific tips
        for shoe_type_key, tip in self.care_tips.items():
            if shoe_type_key in shoe_type:
                return tip
        
        # Default care tip
        return "Clean with mild soap and air dry properly."
    
    def generate_replacement_suggestions(self, user_id):
        """Generate replacement suggestions for user's shoes"""
        if self.interactions_df is None or self.shoes_df is None:
            logger.error("Data not loaded")
            return []
        
        try:
            # Get user's purchases
            user_purchases = self.interactions_df[
                (self.interactions_df['user_id'] == user_id) &
                (self.interactions_df['interaction_type'] == 'purchase')
            ]
            
            if user_purchases.empty:
                return ["No past purchases found for this user."]
            
            suggestions = []
            current_date = datetime.now()
            
            for _, purchase in user_purchases.iterrows():
                shoe_id = purchase['shoe_id']
                purchase_date = pd.to_datetime(purchase['timestamp'])
                
                # Get shoe info
                shoe_info = self.shoes_df[self.shoes_df['shoe_id'] == shoe_id]
                if shoe_info.empty:
                    continue
                
                shoe_row = shoe_info.iloc[0]
                price = shoe_row['price']
                days_since_purchase = (current_date - purchase_date).days
                
                # Check replacement criteria
                replacement_reasons = []
                
                if days_since_purchase > REPLACEMENT_SETTINGS['min_days_old']:
                    replacement_reasons.append(f"Purchased {days_since_purchase} days ago")
                
                if price < REPLACEMENT_SETTINGS['max_price_threshold']:
                    replacement_reasons.append(f"Low price (₹{price})")
                
                # Check usage frequency
                usage_count = len(self.interactions_df[
                    (self.interactions_df['user_id'] == user_id) &
                    (self.interactions_df['shoe_id'] == shoe_id) &
                    (self.interactions_df['interaction_type'].isin(['wear', 'clean']))
                ])
                
                if usage_count > REPLACEMENT_SETTINGS['usage_frequency_threshold']:
                    replacement_reasons.append(f"High usage ({usage_count} interactions)")
                
                if replacement_reasons:
                    suggestions.append({
                        'shoe_id': shoe_id,
                        'shoe_name': shoe_row['name'],
                        'purchase_date': purchase_date.strftime('%Y-%m-%d'),
                        'days_since_purchase': days_since_purchase,
                        'price': price,
                        'usage_count': usage_count,
                        'reasons': replacement_reasons
                    })
            
            return suggestions
        except Exception as e:
            logger.error(f"Error generating replacement suggestions: {e}")
            return []
    
    def save_care_reminders_to_db(self, user_id, reminders):
        """Save care reminders to database"""
        if not self.db_manager.connect():
            logger.error("Failed to connect to database")
            return False
        
        try:
            # Clear existing reminders for this user
            self.db_manager.execute_query(
                "DELETE FROM care_reminders WHERE user_id = %s",
                (user_id,)
            )
            
            # Insert new reminders
            for reminder in reminders:
                if isinstance(reminder, dict):
                    self.db_manager.execute_query(
                        """INSERT INTO care_reminders 
                           (user_id, shoe_id, reminder_type, reminder_message) 
                           VALUES (%s, %s, %s, %s)""",
                        (user_id, reminder['shoe_id'], 'care_tip', reminder['care_tip'])
                    )
            
            logger.info(f"Saved {len(reminders)} care reminders for user {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error saving care reminders: {e}")
            return False
        finally:
            self.db_manager.disconnect()
    
    def save_replacement_suggestions_to_db(self, user_id, suggestions):
        """Save replacement suggestions to database"""
        if not self.db_manager.connect():
            logger.error("Failed to connect to database")
            return False
        
        try:
            # Clear existing suggestions for this user
            self.db_manager.execute_query(
                "DELETE FROM replacement_suggestions WHERE user_id = %s",
                (user_id,)
            )
            
            # Insert new suggestions
            for suggestion in suggestions:
                if isinstance(suggestion, dict):
                    reason_text = '; '.join(suggestion['reasons'])
                    self.db_manager.execute_query(
                        """INSERT INTO replacement_suggestions 
                           (user_id, shoe_id, suggestion_reason, purchase_date, days_since_purchase) 
                           VALUES (%s, %s, %s, %s, %s)""",
                        (user_id, suggestion['shoe_id'], reason_text, 
                         suggestion['purchase_date'], suggestion['days_since_purchase'])
                    )
            
            logger.info(f"Saved {len(suggestions)} replacement suggestions for user {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error saving replacement suggestions: {e}")
            return False
        finally:
            self.db_manager.disconnect()
    
    def get_stored_care_reminders(self, user_id):
        """Get stored care reminders from database"""
        if not self.db_manager.connect():
            logger.error("Failed to connect to database")
            return pd.DataFrame()
        
        try:
            query = """
                SELECT cr.*, s.name as shoe_name, s.type, s.material
                FROM care_reminders cr
                JOIN shoes s ON cr.shoe_id = s.shoe_id
                WHERE cr.user_id = %s AND cr.is_active = TRUE
                ORDER BY cr.created_at DESC
            """
            results = self.db_manager.execute_query(query, (user_id,))
            
            if results:
                return pd.DataFrame(results)
            else:
                return pd.DataFrame()
        except Exception as e:
            logger.error(f"Error getting stored care reminders: {e}")
            return pd.DataFrame()
        finally:
            self.db_manager.disconnect()
    
    def get_stored_replacement_suggestions(self, user_id):
        """Get stored replacement suggestions from database"""
        if not self.db_manager.connect():
            logger.error("Failed to connect to database")
            return pd.DataFrame()
        
        try:
            query = """
                SELECT rs.*, s.name as shoe_name, s.price
                FROM replacement_suggestions rs
                JOIN shoes s ON rs.shoe_id = s.shoe_id
                WHERE rs.user_id = %s AND rs.is_active = TRUE
                ORDER BY rs.days_since_purchase DESC
            """
            results = self.db_manager.execute_query(query, (user_id,))
            
            if results:
                return pd.DataFrame(results)
            else:
                return pd.DataFrame()
        except Exception as e:
            logger.error(f"Error getting stored replacement suggestions: {e}")
            return pd.DataFrame()
        finally:
            self.db_manager.disconnect()
    
    def generate_user_insights(self, user_id):
        """Generate comprehensive user insights"""
        if not self.load_data():
            return {}
        
        try:
            insights = {
                'user_id': user_id,
                'care_reminders': self.generate_care_reminders(user_id),
                'replacement_suggestions': self.generate_replacement_suggestions(user_id),
                'total_purchases': 0,
                'favorite_brands': [],
                'preferred_categories': [],
                'average_price_range': None
            }
            
            # Get user's purchase history
            user_purchases = self.interactions_df[
                (self.interactions_df['user_id'] == user_id) &
                (self.interactions_df['interaction_type'] == 'purchase')
            ]
            
            if not user_purchases.empty:
                insights['total_purchases'] = len(user_purchases)
                
                # Get purchased shoes details
                purchased_shoes = self.shoes_df[
                    self.shoes_df['shoe_id'].isin(user_purchases['shoe_id'])
                ]
                
                if not purchased_shoes.empty:
                    # Favorite brands
                    brand_counts = purchased_shoes['brand'].value_counts()
                    insights['favorite_brands'] = brand_counts.head(3).index.tolist()
                    
                    # Preferred categories
                    category_counts = purchased_shoes['type'].value_counts()
                    insights['preferred_categories'] = category_counts.head(3).index.tolist()
                    
                    # Average price range
                    avg_price = purchased_shoes['price'].mean()
                    insights['average_price_range'] = f"₹{avg_price:.2f}"
            
            return insights
        except Exception as e:
            logger.error(f"Error generating user insights: {e}")
            return {}

# Example usage
if __name__ == "__main__":
    services = PersonalizedServices()
    
    if services.load_data():
        # Test care reminders
        reminders = services.generate_care_reminders("U1")
        print("Care reminders for U1:")
        for reminder in reminders:
            if isinstance(reminder, dict):
                print(f"- {reminder['shoe_name']}: {reminder['care_tip']}")
        
        # Test replacement suggestions
        suggestions = services.generate_replacement_suggestions("U16")
        print("\nReplacement suggestions for U16:")
        for suggestion in suggestions:
            if isinstance(suggestion, dict):
                print(f"- {suggestion['shoe_name']}: {', '.join(suggestion['reasons'])}")
        
        # Test user insights
        insights = services.generate_user_insights("U1")
        print(f"\nUser insights for U1: {insights}") 