import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
from .databaseManager import DatabaseManager
from .config import RECOMMENDATION_SETTINGS
import logging

logger = logging.getLogger(__name__)

class RecommendationEngine:
    def __init__(self):
        self.shoes_df = None
        self.interactions_df = None
        self.users_df = None
        self.tfidf_matrix = None
        self.similarity_matrix = None
        self.vectorizer = None
        self.db_manager = DatabaseManager()
    
    def load_data(self):
        """Load data from database"""
        if not self.db_manager.connect():
            logger.error("Failed to connect to database")
            return False
        
        try:
            self.shoes_df = self.db_manager.read_table('shoes')
            self.interactions_df = self.db_manager.read_table('interactions')
            self.users_df = self.db_manager.read_table('users')
            
            logger.info("Data loaded successfully for recommendation engine")
            return True
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            return False
        finally:
            self.db_manager.disconnect()
    
    def prepare_content_vectors(self):
        """Prepare content-based feature vectors for shoes"""
        if self.shoes_df is None:
            logger.error("Shoes data not loaded")
            return False
        
        try:
            # Create content string combining type, material, and brand
            self.shoes_df['content'] = (
                self.shoes_df['type'].fillna('') + ' ' +
                self.shoes_df['material'].fillna('') + ' ' +
                self.shoes_df['brand'].fillna('')
            )
            
            # Create TF-IDF vectors
            self.vectorizer = TfidfVectorizer(
                max_features=1000,
                stop_words='english',
                ngram_range=(1, 2)
            )
            
            self.tfidf_matrix = self.vectorizer.fit_transform(self.shoes_df['content'])
            self.similarity_matrix = cosine_similarity(self.tfidf_matrix)
            
            logger.info("Content vectors prepared successfully")
            return True
        except Exception as e:
            logger.error(f"Error preparing content vectors: {e}")
            return False
    
    def get_user_history(self, user_id):
        """Get user's interaction history"""
        if self.interactions_df is None:
            return pd.DataFrame()
        
        user_history = self.interactions_df[
            (self.interactions_df['user_id'] == user_id) &
            (self.interactions_df['interaction_type'].isin(['view', 'purchase']))
        ]
        
        return user_history
    
    def recommend_shoes_content_based(self, user_id, top_n=None):
        """Generate content-based shoe recommendations"""
        if top_n is None:
            top_n = RECOMMENDATION_SETTINGS['top_n_recommendations']
        
        if self.similarity_matrix is None:
            logger.error("Similarity matrix not prepared")
            return pd.DataFrame()
        
        # Get user history
        user_history = self.get_user_history(user_id)
        
        if user_history.empty:
            # If no history, return random recommendations
            logger.info(f"No history for user {user_id}, returning random recommendations")
            return self.shoes_df.sample(min(top_n, len(self.shoes_df)))[['shoe_id', 'name', 'type', 'brand', 'price']]
        
        # Get shoes the user has interacted with
        user_shoe_ids = user_history['shoe_id'].unique()
        user_shoe_indices = []
        
        for shoe_id in user_shoe_ids:
            shoe_idx = self.shoes_df[self.shoes_df['shoe_id'] == shoe_id].index
            if len(shoe_idx) > 0:
                user_shoe_indices.append(shoe_idx[0])
        
        if not user_shoe_indices:
            return self.shoes_df.sample(min(top_n, len(self.shoes_df)))[['shoe_id', 'name', 'type', 'brand', 'price']]
        
        # Calculate similarity scores
        user_similarities = self.similarity_matrix[user_shoe_indices].mean(axis=0)
        
        # Get top similar shoes (excluding already interacted ones)
        top_indices = np.argsort(user_similarities)[::-1]
        
        # Filter out shoes user has already interacted with
        recommended_shoes = []
        for idx in top_indices:
            if len(recommended_shoes) >= top_n:
                break
            shoe_id = self.shoes_df.iloc[idx]['shoe_id']
            if shoe_id not in user_shoe_ids:
                recommended_shoes.append(idx)
        
        if not recommended_shoes:
            return self.shoes_df.sample(min(top_n, len(self.shoes_df)))[['shoe_id', 'name', 'type', 'brand', 'price']]
        
        result_df = self.shoes_df.iloc[recommended_shoes][['shoe_id', 'name', 'type', 'brand', 'price']].copy()
        result_df['similarity_score'] = user_similarities[recommended_shoes]
        
        return result_df.head(top_n)
    
    def get_popular_shoes(self, top_n=None):
        """Get most popular shoes based on interactions"""
        if top_n is None:
            top_n = RECOMMENDATION_SETTINGS['top_n_recommendations']
        
        if self.interactions_df is None:
            return pd.DataFrame()
        
        # Count interactions per shoe
        shoe_counts = self.interactions_df['shoe_id'].value_counts()
        
        # Get top shoes
        top_shoes = shoe_counts.head(top_n).index.tolist()
        
        # Get shoe details
        popular_shoes = self.shoes_df[self.shoes_df['shoe_id'].isin(top_shoes)][['shoe_id', 'name', 'type', 'brand', 'price']]
        popular_shoes['interaction_count'] = popular_shoes['shoe_id'].map(shoe_counts)
        
        return popular_shoes.sort_values('interaction_count', ascending=False)
    
    def get_shoes_by_category(self, category, top_n=None):
        """Get shoes by category"""
        if top_n is None:
            top_n = RECOMMENDATION_SETTINGS['top_n_recommendations']
        
        if self.shoes_df is None:
            return pd.DataFrame()
        
        category_shoes = self.shoes_df[self.shoes_df['type'].str.lower() == category.lower()]
        
        if len(category_shoes) == 0:
            return pd.DataFrame()
        
        return category_shoes.head(top_n)[['shoe_id', 'name', 'type', 'brand', 'price']]
    
    def get_shoes_by_price_range(self, min_price, max_price, top_n=None):
        """Get shoes within a price range"""
        if top_n is None:
            top_n = RECOMMENDATION_SETTINGS['top_n_recommendations']
        
        if self.shoes_df is None:
            return pd.DataFrame()
        
        price_filtered = self.shoes_df[
            (self.shoes_df['price'] >= min_price) & 
            (self.shoes_df['price'] <= max_price)
        ]
        
        return price_filtered.head(top_n)[['shoe_id', 'name', 'type', 'brand', 'price']]
    
    def save_recommendations_to_db(self, user_id, recommendations_df, recommendation_type='content_based'):
        """Save recommendations to database"""
        if not self.db_manager.connect():
            logger.error("Failed to connect to database")
            return False
        
        try:
            # Clear existing recommendations for this user
            self.db_manager.execute_query(
                "DELETE FROM shoe_recommendations WHERE user_id = %s",
                (user_id,)
            )
            
            # Insert new recommendations
            for _, row in recommendations_df.iterrows():
                self.db_manager.execute_query(
                    """INSERT INTO shoe_recommendations 
                       (user_id, shoe_id, recommendation_score, recommendation_type) 
                       VALUES (%s, %s, %s, %s)""",
                    (user_id, row['shoe_id'], 
                     row.get('similarity_score', 0.0), recommendation_type)
                )
            
            logger.info(f"Saved {len(recommendations_df)} recommendations for user {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error saving recommendations: {e}")
            return False
        finally:
            self.db_manager.disconnect()
    
    def get_stored_recommendations(self, user_id):
        """Get stored recommendations from database"""
        if not self.db_manager.connect():
            logger.error("Failed to connect to database")
            return pd.DataFrame()
        
        try:
            query = """
                SELECT sr.*, s.name, s.type, s.brand, s.price
                FROM shoe_recommendations sr
                JOIN shoes s ON sr.shoe_id = s.shoe_id
                WHERE sr.user_id = %s
                ORDER BY sr.recommendation_score DESC
            """
            results = self.db_manager.execute_query(query, (user_id,))
            
            if results:
                return pd.DataFrame(results)
            else:
                return pd.DataFrame()
        except Exception as e:
            logger.error(f"Error getting stored recommendations: {e}")
            return pd.DataFrame()
        finally:
            self.db_manager.disconnect()

# Example usage
if __name__ == "__main__":
    engine = RecommendationEngine()
    
    if engine.load_data():
        engine.prepare_content_vectors()
        
        # Test recommendations
        recommendations = engine.recommend_shoes_content_based("U1")
        print("Recommendations for U1:")
        print(recommendations)
        
        # Test popular shoes
        popular = engine.get_popular_shoes()
        print("\nPopular shoes:")
        print(popular) 