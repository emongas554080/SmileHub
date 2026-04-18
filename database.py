import mysql.connector
from mysql.connector import Error, pooling
import os
from datetime import datetime
import traceback
import sys

## Step12 Creates a visual pie chart where each slice represents a dental service, with the slice size proportional to that service's revenue contribution, and adds a color-coded legend showing percentages and amounts.
class DatabaseConnection:
    _connection_pool = None
    _connection_error = False

    @staticmethod
    def initialize_connection_pool():
        """Initialize MySQL connection pool"""
        try:
            DatabaseConnection._connection_pool = pooling.MySQLConnectionPool(
                pool_name="smilehub_pool",
                pool_size=5,
                pool_reset_session=True,
                host="localhost",
                user="root",
                password="",  # XAMPP default is empty
                database="smile_hub_dental",
                charset='utf8mb4',
                collation='utf8mb4_unicode_ci',
                auth_plugin='mysql_native_password'
            )
            print("✓ Database connection pool initialized successfully")
            DatabaseConnection._connection_error = False
            return True
        except Error as e:
            print(f"✗ Error initializing connection pool: {e}")
            DatabaseConnection._connection_error = True
            return False

    @staticmethod
    def get_connection():
        """Get a connection from the pool"""
        if DatabaseConnection._connection_pool is None:
            if not DatabaseConnection.initialize_connection_pool():
                return None

        try:
            connection = DatabaseConnection._connection_pool.get_connection()
            if connection.is_connected():
                return connection
            else:
                return None
        except Error as e:
            print(f"✗ Error getting connection from pool: {e}")
            DatabaseConnection._connection_error = True
            return None

    @staticmethod
    def execute_query(query, params=None, fetch_one=False, fetch_all=False, commit=False, return_last_id=False):
        """Execute a query with proper error handling"""
        connection = None
        cursor = None
        result = None

        try:
            connection = DatabaseConnection.get_connection()
            if connection is None:
                print("Failed to get database connection")
                return None

            cursor = connection.cursor(dictionary=True)

            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)

            if commit:
                connection.commit()
                if return_last_id:
                    cursor.execute("SELECT LAST_INSERT_ID() as id")
                    result = cursor.fetchone()['id']
                else:
                    result = True
            elif fetch_one:
                result = cursor.fetchone()
            elif fetch_all:
                result = cursor.fetchall()
            else:
                result = cursor.rowcount

        except Error as e:
            print(f"✗ Database error: {e}")
            print(f"Query: {query}")
            if params:
                print(f"Params: {params}")
            if connection and commit:
                connection.rollback()
            result = None
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

        return result

    @staticmethod
    def check_connection():
        """Check if database connection is working"""
        try:
            connection = DatabaseConnection.get_connection()
            if connection and connection.is_connected():
                connection.close()
                return True
            return False
        except:
            return False

    @staticmethod
    def create_database_if_not_exists():
        """Create database if it doesn't exist"""
        try:
            # Connect without database
            connection = mysql.connector.connect(
                host="localhost",
                user="root",
                password="",
                auth_plugin='mysql_native_password'
            )

            cursor = connection.cursor()
            cursor.execute(
                "CREATE DATABASE IF NOT EXISTS smile_hub_dental CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            print("✓ Database 'smile_hub_dental' ready")

            cursor.close()
            connection.close()
            return True
        except Error as e:
            print(f"✗ Error creating database: {e}")
            return False

    @staticmethod
    def is_connected():
        """Check if database is connected"""
        return not DatabaseConnection._connection_error and DatabaseConnection._connection_pool is not None

