import logging
from recommendation_system.data_loader import DataLoader
from recommendation_system.recommendation_engine import RecommendationEngine
from recommendation_system.personalized_services import PersonalizedServices
from recommendation_system.databaseManager import DatabaseManager
import pandas as pd
from typing import List, Dict, Union, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('recommender.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class AnalogDotsRecommender:
    def __init__(self):
        """Initialize the recommendation system components"""
        self.data_loader = DataLoader()
        self.recommendation_engine = RecommendationEngine()
        self.personalized_services = PersonalizedServices()
        self.db_manager = DatabaseManager()
        
    def initialize_system(self) -> bool:
        """Initialize the recommendation system
        
        Returns:
            bool: True if initialization was successful, False otherwise
        """
        logger.info("Initializing AnalogDots Recommendation System...")
        
        try:
            # Load data from CSV and populate database
            if not self.data_loader.run_full_loading_process():
                logger.error("Failed to load data")
                return False
            
            # Initialize recommendation engine
            if not self.recommendation_engine.load_data():
                logger.error("Failed to load data for recommendation engine")
                return False
            
            if not self.recommendation_engine.prepare_content_vectors():
                logger.error("Failed to prepare content vectors")
                return False
            
            # Initialize personalized services
            if not self.personalized_services.load_data():
                logger.error("Failed to load data for personalized services")
                return False
            
            logger.info("System initialized successfully")
            return True
        
        except Exception as e:
            logger.error(f"System initialization failed: {str(e)}", exc_info=True)
            return False
    
    def get_recommendations(self, user_id: str, top_n: int = 5) -> pd.DataFrame:
        """Get shoe recommendations for a user
        
        Args:
            user_id: ID of the user
            top_n: Number of recommendations to return
            
        Returns:
            DataFrame containing recommendations or empty DataFrame on error
        """
        try:
            logger.info(f"Getting recommendations for user {user_id}")
            recommendations = self.recommendation_engine.recommend_shoes_content_based(user_id, top_n)
            
            # Save recommendations to database
            if not recommendations.empty:
                self.recommendation_engine.save_recommendations_to_db(user_id, recommendations)
            
            return recommendations
        
        except Exception as e:
            logger.error(f"Error getting recommendations for user {user_id}: {str(e)}", exc_info=True)
            return pd.DataFrame()
    
    def get_care_reminders(self, user_id: str) -> List[Dict[str, str]]:
        """Get care reminders for a user
        
        Args:
            user_id: ID of the user
            
        Returns:
            List of care reminders or empty list on error
        """
        try:
            logger.info(f"Getting care reminders for user {user_id}")
            reminders = self.personalized_services.generate_care_reminders(user_id)
            
            # Save reminders to database
            if reminders:
                self.personalized_services.save_care_reminders_to_db(user_id, reminders)
            
            return reminders
        
        except Exception as e:
            logger.error(f"Error getting care reminders for user {user_id}: {str(e)}", exc_info=True)
            return []
    
    def get_replacement_suggestions(self, user_id: str) -> List[Dict[str, Union[str, float, List[str]]]]:
        """Get replacement suggestions for a user
        
        Args:
            user_id: ID of the user
            
        Returns:
            List of replacement suggestions or empty list on error
        """
        try:
            logger.info(f"Getting replacement suggestions for user {user_id}")
            suggestions = self.personalized_services.generate_replacement_suggestions(user_id)
            
            # Save suggestions to database
            if suggestions:
                self.personalized_services.save_replacement_suggestions_to_db(user_id, suggestions)
            
            return suggestions
        
        except Exception as e:
            logger.error(f"Error getting replacement suggestions for user {user_id}: {str(e)}", exc_info=True)
            return []
    
    def get_user_insights(self, user_id: str) -> Dict[str, Union[int, List[str], str]]:
        """Get comprehensive user insights
        
        Args:
            user_id: ID of the user
            
        Returns:
            Dictionary containing user insights or empty dict on error
        """
        try:
            logger.info(f"Getting user insights for user {user_id}")
            return self.personalized_services.generate_user_insights(user_id)
        
        except Exception as e:
            logger.error(f"Error getting user insights for user {user_id}: {str(e)}", exc_info=True)
            return {}
    
    def get_popular_shoes(self, top_n: int = 5) -> pd.DataFrame:
        """Get most popular shoes
        
        Args:
            top_n: Number of popular shoes to return
            
        Returns:
            DataFrame containing popular shoes or empty DataFrame on error
        """
        try:
            logger.info(f"Getting top {top_n} popular shoes")
            return self.recommendation_engine.get_popular_shoes(top_n)
        
        except Exception as e:
            logger.error(f"Error getting popular shoes: {str(e)}", exc_info=True)
            return pd.DataFrame()
    
    def get_shoes_by_category(self, category: str, top_n: int = 5) -> pd.DataFrame:
        """Get shoes by category
        
        Args:
            category: Category of shoes to retrieve
            top_n: Number of shoes to return
            
        Returns:
            DataFrame containing shoes in category or empty DataFrame on error
        """
        try:
            logger.info(f"Getting top {top_n} shoes in category {category}")
            return self.recommendation_engine.get_shoes_by_category(category, top_n)
        
        except Exception as e:
            logger.error(f"Error getting shoes by category {category}: {str(e)}", exc_info=True)
            return pd.DataFrame()
    
    def get_shoes_by_price_range(self, min_price: float, max_price: float, top_n: int = 5) -> pd.DataFrame:
        """Get shoes within a price range
        
        Args:
            min_price: Minimum price of shoes
            max_price: Maximum price of shoes
            top_n: Number of shoes to return
            
        Returns:
            DataFrame containing shoes in price range or empty DataFrame on error
        """
        try:
            logger.info(f"Getting top {top_n} shoes in price range {min_price}-{max_price}")
            return self.recommendation_engine.get_shoes_by_price_range(min_price, max_price, top_n)
        
        except Exception as e:
            logger.error(f"Error getting shoes by price range {min_price}-{max_price}: {str(e)}", exc_info=True)
            return pd.DataFrame()


def print_recommendations(recommendations: pd.DataFrame, title: str = "Recommendations") -> None:
    """Print recommendations in a formatted way
    
    Args:
        recommendations: DataFrame containing recommendations
        title: Title to display above recommendations
    """
    print(f"\n{title}:")
    print("-" * 50)
    if recommendations.empty:
        print("No recommendations found.")
    else:
        for idx, row in recommendations.iterrows():
            print(f"{idx+1}. {row['name']} ({row['brand']}) - ₹{row['price']:.2f}")
            if 'similarity_score' in row:
                print(f"   Similarity Score: {row['similarity_score']:.3f}")
            if 'reason' in row:
                print(f"   Reason: {row['reason']}")


def print_care_reminders(reminders: List[Dict[str, str]]) -> None:
    """Print care reminders in a formatted way
    
    Args:
        reminders: List of care reminder dictionaries
    """
    print("\nCare Reminders:")
    print("-" * 50)
    if not reminders:
        print("No care reminders found.")
    else:
        for i, reminder in enumerate(reminders, 1):
            if isinstance(reminder, dict):
                print(f"{i}. {reminder['shoe_name']} ({reminder['material']})")
                print(f"   Tip: {reminder['care_tip']}")
                if 'last_cleaned' in reminder:
                    print(f"   Last cleaned: {reminder['last_cleaned']}")
            else:
                print(f"{i}. {reminder}")


def print_replacement_suggestions(suggestions: List[Dict[str, Union[str, float, List[str]]]]) -> None:
    """Print replacement suggestions in a formatted way
    
    Args:
        suggestions: List of replacement suggestion dictionaries
    """
    print("\nReplacement Suggestions:")
    print("-" * 50)
    if not suggestions:
        print("No replacement suggestions found.")
    else:
        for i, suggestion in enumerate(suggestions, 1):
            if isinstance(suggestion, dict):
                print(f"{i}. {suggestion['shoe_name']} (₹{suggestion['price']:.2f})")
                print(f"   Purchased: {suggestion['purchase_date']} ({suggestion['days_since_purchase']} days ago)")
                print(f"   Usage: {suggestion['usage']} miles/hours")
                print(f"   Reasons: {', '.join(suggestion['reasons'])}")
            else:
                print(f"{i}. {suggestion}")


def main() -> None:
    """Main function to demonstrate the system"""
    print("=" * 60)
    print("AnalogDots Shoe Recommendation System")
    print("=" * 60)
    
    # Initialize the system
    recommender = AnalogDotsRecommender()
    
    if not recommender.initialize_system():
        print("Failed to initialize the system. Please check the logs.")
        return
    
    print("\nSystem initialized successfully!")
    
    # Demo with different users
    test_users = ["U1", "U16", "U50"]
    
    for user_id in test_users:
        print(f"\n{'='*20} User {user_id} {'='*20}")
        
        # Get recommendations
        recommendations = recommender.get_recommendations(user_id)
        print_recommendations(recommendations, f"Recommendations for {user_id}")
        
        # Get care reminders
        care_reminders = recommender.get_care_reminders(user_id)
        print_care_reminders(care_reminders)
        
        # Get replacement suggestions
        replacement_suggestions = recommender.get_replacement_suggestions(user_id)
        print_replacement_suggestions(replacement_suggestions)
        
        # Get user insights
        insights = recommender.get_user_insights(user_id)
        if insights:
            print(f"\nUser Insights for {user_id}:")
            print("-" * 30)
            print(f"Total Purchases: {insights.get('total_purchases', 0)}")
            print(f"Favorite Brands: {', '.join(insights.get('favorite_brands', []))}")
            print(f"Preferred Categories: {', '.join(insights.get('preferred_categories', []))}")
            print(f"Average Price Range: ₹{insights.get('average_price', 'N/A')}")
            print(f"Last Purchase Date: {insights.get('last_purchase_date', 'N/A')}")
    
    # Show popular shoes
    popular_shoes = recommender.get_popular_shoes()
    print_recommendations(popular_shoes, "Most Popular Shoes")
    
    # Show shoes by category
    categories = ["Running", "Formal", "Sports"]
    for category in categories:
        category_shoes = recommender.get_shoes_by_category(category)
        print_recommendations(category_shoes, f"Top {category} Shoes")
    
    # Show shoes by price range
    price_range_shoes = recommender.get_shoes_by_price_range(2000, 5000)
    print_recommendations(price_range_shoes, "Shoes in ₹2000-₹5000 Range")
    
    print("\n" + "=" * 60)
    print("Demo completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()