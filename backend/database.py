import mysql.connector
import os
from dotenv import load_dotenv
from loguru import logger

load_dotenv()

class Database:
    def __init__(self, host: str = None, user: str = None, password: str = None, database: str = None):
        """Initialize MySQL database connection"""
        self.host = host or os.getenv('MYSQL_HOST', 'localhost')
        self.user = user or os.getenv('MYSQL_USER', 'root')
        self.password = password or os.getenv('MYSQL_PASSWORD', '')
        self.database = database or os.getenv('MYSQL_DATABASE', 'omnistore')
        
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                autocommit=True
            )
            self.cursor = self.connection.cursor()
            logger.info(f"Connected to database: {self.database}")
        except Exception as e:
            logger.error(f"Database connection error: {e}")
            raise
    
    def get_connection(self):
        """Get database connection"""
        return self.connection
    
    def get_cursor(self, dictionary=False):
        """Get database cursor"""
        return self.connection.cursor(dictionary=dictionary)
    
    def close(self):
        """Close the database connection"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        logger.info("Database connection closed")