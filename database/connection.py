import mysql.connector
from mysql.connector import pooling
from mysql.connector import Error
from config.settings import DB_CONFIG

connection_pool = None

def initialize_pool():
    global connection_pool
    try:
        connection_pool = mysql.connector.pooling.MySQLConnectionPool(
            pool_name="school_pool",
            pool_size=5,
            pool_reset_session=True,
            **DB_CONFIG
        )
    except Error as e:
        print(f"Critical Error: Failed to create database connection pool.\n{e}")

def get_connection():
    try:
        if connection_pool is None:
            raise Exception("Connection pool is not initialized.")
        return connection_pool.get_connection()
    except Error as e:
        print(f"Error retrieving connection from pool: {e}")
        return None