import mysql.connector
import pandas as pd
from sqlalchemy import create_engine, text
from .config import DB_CONFIG, DATABASE_URL
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.connection = None
        self.engine = None
    
    def connect(self):
        """Establish database connection"""
        try:
            self.connection = mysql.connector.connect(**DB_CONFIG)
            self.engine = create_engine(DATABASE_URL)
            logger.info("Database connection established successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            return False
    
    def disconnect(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
        if self.engine:
            self.engine.dispose()
        logger.info("Database connection closed")
    
    def execute_query(self, query, params=None):
        """Execute a query and return results"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(query, params or ())
            results = cursor.fetchall()
            cursor.close()
            return results
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            return None
    
    def execute_many(self, query, params_list):
        """Execute multiple queries with different parameters"""
        try:
            cursor = self.connection.cursor()
            cursor.executemany(query, params_list)
            self.connection.commit()
            cursor.close()
            return True
        except Exception as e:
            logger.error(f"Error executing multiple queries: {e}")
            return False
    
    def insert_dataframe(self, df, table_name, if_exists='append'):
        """Insert pandas DataFrame into MySQL table"""
        try:
            df.to_sql(table_name, self.engine, if_exists=if_exists, index=False)
            logger.info(f"Data inserted into {table_name} successfully")
            return True
        except Exception as e:
            logger.error(f"Error inserting data into {table_name}: {e}")
            return False
    
    def read_table(self, table_name, conditions=None):
        """Read data from MySQL table into pandas DataFrame"""
        try:
            query = f"SELECT * FROM {table_name}"
            if conditions:
                query += f" WHERE {conditions}"
            
            df = pd.read_sql(query, self.engine)
            return df
        except Exception as e:
            logger.error(f"Error reading from {table_name}: {e}")
            return pd.DataFrame()
    
    def table_exists(self, table_name):
        """Check if a table exists"""
        try:
            cursor = self.connection.cursor()
            cursor.execute(f"SHOW TABLES LIKE '{table_name}'")
            result = cursor.fetchone()
            cursor.close()
            return result is not None
        except Exception as e:
            logger.error(f"Error checking if table {table_name} exists: {e}")
            return False
    
    def get_table_count(self, table_name):
        """Get the number of rows in a table"""
        try:
            cursor = self.connection.cursor()
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            cursor.close()
            return count
        except Exception as e:
            logger.error(f"Error getting count for {table_name}: {e}")
            return 0

# Global database manager instance
db_manager = DatabaseManager() 