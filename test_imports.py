#!/usr/bin/env python3
"""
Simple test script to verify all imports are working
"""

import sys
import os

# Add current directory to Python path
sys.path.append('.')

def test_imports():
    """Test all imports"""
    print("Testing imports...")
    
    try:
        # Test recommendation system imports
        from recommendation_system.data_loader import DataLoader
        print("✓ DataLoader import successful")
        
        from recommendation_system.recommendation_engine import RecommendationEngine
        print("✓ RecommendationEngine import successful")
        
        from recommendation_system.personalized_services import PersonalizedServices
        print("✓ PersonalizedServices import successful")
        
        from recommendation_system.databaseManager import DatabaseManager
        print("✓ DatabaseManager import successful")
        
        from recommendation_system.config import DATA_PATHS
        print("✓ Config import successful")
        
        # Test main application import
        from main import AnalogDotsRecommender
        print("✓ AnalogDotsRecommender import successful")
        
        print("\n🎉 All imports successful!")
        return True
        
    except Exception as e:
        print(f"✗ Import error: {e}")
        return False

def test_data_loading():
    """Test data loading functionality"""
    print("\nTesting data loading...")
    
    try:
        from recommendation_system.data_loader import DataLoader
        
        loader = DataLoader()
        
        # Test CSV loading
        if loader.load_csv_data():
            print("✓ CSV data loaded successfully")
            print(f"  - Users: {len(loader.users_df)}")
            print(f"  - Shoes: {len(loader.shoes_df)}")
            print(f"  - Interactions: {len(loader.interactions_df)}")
            return True
        else:
            print("✗ CSV data loading failed")
            return False
            
    except Exception as e:
        print(f"✗ Data loading error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("AnalogDots Recommendation System - Import Test")
    print("=" * 50)
    
    # Test imports
    imports_ok = test_imports()
    
    # Test data loading
    data_ok = test_data_loading()
    
    print("\n" + "=" * 50)
    if imports_ok and data_ok:
        print("🎉 All tests passed! System is ready to use.")
    else:
        print("❌ Some tests failed. Please check the errors above.")
    print("=" * 50) 