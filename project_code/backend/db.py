import mysql.connector
from mysql.connector import Error
from contextlib import contextmanager
import os
from datetime import datetime
from backend.config import MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DB

class Database:
    def __init__(self):
        self.host = MYSQL_HOST
        self.user = MYSQL_USER
        self.password = MYSQL_PASSWORD
        self.database = MYSQL_DB
        self.init_database()
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        connection = None
        try:
            connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                charset='utf8mb4',
                collation='utf8mb4_unicode_ci'
            )
            yield connection
        except Error as e:
            print(f"Database error: {e}")
            if connection:
                connection.rollback()
            raise e
        finally:
            if connection and connection.is_connected():
                connection.close()
    
    def create_database_if_not_exists(self):
        """Create database if it doesn't exist"""
        connection = None
        try:
            connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password
            )
            cursor = connection.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.database} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            connection.commit()
            print(f"Database '{self.database}' created or already exists")
        except Error as e:
            print(f"Error creating database: {e}")
            # Don't raise error for development - just print warning
            print("WARNING: Could not connect to MySQL. Please ensure:")
            print("1. MySQL server is running")
            print("2. Credentials in config.py are correct") 
            print("3. User has permission to create databases")
        finally:
            if connection and connection.is_connected():
                connection.close()
    
    def init_database(self):
        """Initialize database with required tables"""
        self.create_database_if_not_exists()
        
        try:
            with self.get_connection() as connection:
                cursor = connection.cursor()
                
                # Users table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        name VARCHAR(255) NOT NULL,
                        email VARCHAR(255),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        push_subscription TEXT,
                        is_active BOOLEAN DEFAULT TRUE,
                        INDEX idx_email (email)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                ''')
                
                # Topics table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS topics (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        user_id INT NOT NULL,
                        name VARCHAR(255) NOT NULL,
                        description TEXT,
                        difficulty INT DEFAULT 3,
                        study_hours DECIMAL(5,2) DEFAULT 0.00,
                        total_study_time DECIMAL(5,2) DEFAULT 0.00,
                        retention_score DECIMAL(3,2) DEFAULT 0.50,
                        last_studied TIMESTAMP NULL,
                        next_revision TIMESTAMP NULL,
                        revision_count INT DEFAULT 0,
                        is_completed BOOLEAN DEFAULT FALSE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                        INDEX idx_user_id (user_id),
                        INDEX idx_next_revision (next_revision)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                ''')
                
                # Study sessions table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS study_sessions (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        topic_id INT NOT NULL,
                        user_id INT NOT NULL,
                        study_time DECIMAL(5,2) NOT NULL,
                        performance_score DECIMAL(3,2),
                        notes TEXT,
                        session_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE,
                        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                        INDEX idx_topic_id (topic_id),
                        INDEX idx_user_id (user_id),
                        INDEX idx_session_date (session_date)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                ''')
                
                # Notifications table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS notifications (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        user_id INT NOT NULL,
                        topic_id INT NOT NULL,
                        title VARCHAR(255) NOT NULL,
                        message TEXT NOT NULL,
                        scheduled_time TIMESTAMP NOT NULL,
                        sent_at TIMESTAMP NULL,
                        is_sent BOOLEAN DEFAULT FALSE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                        FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE,
                        INDEX idx_user_id (user_id),
                        INDEX idx_scheduled_time (scheduled_time),
                        INDEX idx_is_sent (is_sent)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                ''')
                
                connection.commit()
                print("Database tables created successfully")
                
        except Error as e:
            print(f"Error initializing database: {e}")
            print("WARNING: Database tables could not be created.")
            print("The application will run in limited mode without database functionality.")

# Global database instance
db = Database()

# Legacy function for backward compatibility
def get_db_connection():
    """Legacy function - use db.get_connection() context manager instead"""
    return mysql.connector.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DB
    )
