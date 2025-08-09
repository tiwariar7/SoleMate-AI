#!/usr/bin/env python3
"""
Test script for AnalogDots Shoe Recommendation System
"""

import sys
import logging
from recommendation_system.databaseManager import DatabaseManager
from recommendation_system.data_loader import DataLoader
from recommendation_system.recommendation_engine import RecommendationEngine
from recommendation_system.personalized_services import PersonalizedServices

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_database_connection():
    """Test database connection"""
    print("Testing database connection...")
    try:
        db_manager = DatabaseManager()
        if db_manager.connect():
            print("✓ Database connection successful")
            
            # Test basic queries
            tables = ['users', 'shoes', 'interactions']
            for table in tables:
                count = db_manager.get_table_count(table)
                print(f"✓ Table {table}: {count} records")
            
            db_manager.disconnect()
            return True
        else:
            print("✗ Database connection failed")
            return False
    except Exception as e:
        print(f"✗ Database test error: {e}")
        return False

def test_data_loader():
    """Test data loading functionality"""
    print("\nTesting data loader...")
    try:
        loader = DataLoader()
        
        # Test CSV loading
        if loader.load_csv_data():
            print("✓ CSV data loaded successfully")
            print(f"  - Users: {len(loader.users_df)}")
            print(f"  - Shoes: {len(loader.shoes_df)}")
            print(f"  - Interactions: {len(loader.interactions_df)}")
        else:
            print("✗ CSV data loading failed")
            return False
        
        # Test data processing
        if loader.process_shoes_data():
            print("✓ Shoes data processed successfully")
        else:
            print("✗ Shoes data processing failed")
            return False
        
        if loader.process_interactions_data():
            print("✓ Interactions data processed successfully")
        else:
            print("✗ Interactions data processing failed")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Data loader test error: {e}")
        return False

def test_recommendation_engine():
    """Test recommendation engine"""
    print("\nTesting recommendation engine...")
    try:
        engine = RecommendationEngine()
        
        # Test data loading
        if engine.load_data():
            print("✓ Recommendation engine data loaded")
        else:
            print("✗ Recommendation engine data loading failed")
            return False
        
        # Test content vector preparation
        if engine.prepare_content_vectors():
            print("✓ Content vectors prepared successfully")
        else:
            print("✗ Content vector preparation failed")
            return False
        
        # Test recommendations
        recommendations = engine.recommend_shoes_content_based("U1", 3)
        if not recommendations.empty:
            print(f"✓ Generated {len(recommendations)} recommendations for U1")
        else:
            print("✗ Recommendation generation failed")
            return False
        
        # Test popular shoes
        popular = engine.get_popular_shoes(3)
        if not popular.empty:
            print(f"✓ Generated {len(popular)} popular shoes")
        else:
            print("✗ Popular shoes generation failed")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Recommendation engine test error: {e}")
        return False

def test_personalized_services():
    """Test personalized services"""
    print("\nTesting personalized services...")
    try:
        services = PersonalizedServices()
        
        # Test data loading
        if services.load_data():
            print("✓ Personalized services data loaded")
        else:
            print("✗ Personalized services data loading failed")
            return False
        
        # Test care reminders
        care_reminders = services.generate_care_reminders("U1")
        if care_reminders:
            print(f"✓ Generated {len(care_reminders)} care reminders for U1")
        else:
            print("✓ No care reminders for U1 (expected for new users)")
        
        # Test replacement suggestions
        replacement_suggestions = services.generate_replacement_suggestions("U16")
        if replacement_suggestions:
            print(f"✓ Generated {len(replacement_suggestions)} replacement suggestions for U16")
        else:
            print("✓ No replacement suggestions for U16")
        
        # Test user insights
        insights = services.generate_user_insights("U1")
        if insights:
            print("✓ Generated user insights successfully")
        else:
            print("✗ User insights generation failed")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Personalized services test error: {e}")
        return False

def test_integration():
    """Test full system integration"""
    print("\nTesting system integration...")
    try:
        from main import AnalogDotsRecommender
        
        recommender = AnalogDotsRecommender()
        
        # Test system initialization
        if recommender.initialize_system():
            print("✓ System initialization successful")
        else:
            print("✗ System initialization failed")
            return False
        
        # Test basic functionality
        test_user = "U1"
        
        recommendations = recommender.get_recommendations(test_user, 3)
        if not recommendations.empty:
            print(f"✓ Generated {len(recommendations)} recommendations")
        
        care_reminders = recommender.get_care_reminders(test_user)
        if care_reminders:
            print(f"✓ Generated {len(care_reminders)} care reminders")
        
        replacement_suggestions = recommender.get_replacement_suggestions(test_user)
        if replacement_suggestions:
            print(f"✓ Generated {len(replacement_suggestions)} replacement suggestions")
        
        insights = recommender.get_user_insights(test_user)
        if insights:
            print("✓ Generated user insights")
        
        return True
    except Exception as e:
        print(f"✗ Integration test error: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("AnalogDots Shoe Recommendation System - Test Suite")
    print("=" * 60)
    
    tests = [
        ("Database Connection", test_database_connection),
        ("Data Loader", test_data_loader),
        ("Recommendation Engine", test_recommendation_engine),
        ("Personalized Services", test_personalized_services),
        ("System Integration", test_integration)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if test_func():
                passed += 1
                print(f"✓ {test_name} PASSED")
            else:
                print(f"✗ {test_name} FAILED")
        except Exception as e:
            print(f"✗ {test_name} ERROR: {e}")
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed}/{total} tests passed")
    print("=" * 60)
    
    if passed == total:
        print("🎉 All tests passed! System is working correctly.")
        return True
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 