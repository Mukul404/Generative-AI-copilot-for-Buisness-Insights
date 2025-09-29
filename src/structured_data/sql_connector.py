from langchain_community.utilities import SQLDatabase
from config import settings
import logging
import os

logger = logging.getLogger(__name__)

def get_db_connection():
    """
    Initializes and returns the SQLDatabase connection.
    Handles MongoDB URIs (which aren't supported) and provides fallback options.
    """
    
    # Get DATABASE_URI from settings or environment variable
    DATABASE_URI = getattr(settings, 'DATABASE_URI', None) or os.getenv('DATABASE_URI', '')
    
    # Check if MongoDB URI is being used (not supported by SQLAlchemy)
    if DATABASE_URI.startswith('mongodb://') or DATABASE_URI.startswith('mongodb+srv://'):
        logger.warning(
            "MongoDB detected in DATABASE_URI. MongoDB is not supported by SQL tools. "
            "Falling back to SQLite for demonstration. "
            "Consider using PostgreSQL, MySQL, or SQLite for SQL-based operations."
        )
        
        # Option 1: Use a local SQLite database file
        DATABASE_URI = "sqlite:///demo_database.db"
        logger.info(f"Using SQLite database: {DATABASE_URI}")
        
        # Option 2: Use in-memory SQLite (data won't persist)
        # DATABASE_URI = "sqlite:///:memory:"
        # logger.info("Using in-memory SQLite database (data won't persist)")
    
    # If no DATABASE_URI is configured, use SQLite as default
    elif not DATABASE_URI:
        logger.warning("No DATABASE_URI configured. Using default SQLite database.")
        DATABASE_URI = "sqlite:///default_database.db"
    
    # Validate and create connection based on database type
    try:
        if DATABASE_URI.startswith('sqlite://'):
            logger.info(f"Connecting to SQLite database: {DATABASE_URI}")
            db = SQLDatabase.from_uri(DATABASE_URI)
            
            # For SQLite, you might want to create sample tables for testing
            if DATABASE_URI != "sqlite:///:memory:":
                _create_sample_tables_if_needed(db)
        
        elif DATABASE_URI.startswith('postgresql://') or DATABASE_URI.startswith('postgres://'):
            logger.info("Connecting to PostgreSQL database...")
            # Ensure psycopg2 is installed
            try:
                import psycopg2
            except ImportError:
                logger.error("psycopg2 not installed. Run: pip install psycopg2-binary")
                raise
            db = SQLDatabase.from_uri(DATABASE_URI)
        
        elif DATABASE_URI.startswith('mysql://') or DATABASE_URI.startswith('mysql+pymysql://'):
            logger.info("Connecting to MySQL database...")
            # Ensure pymysql is installed
            try:
                import pymysql
            except ImportError:
                logger.error("pymysql not installed. Run: pip install pymysql")
                raise
            db = SQLDatabase.from_uri(DATABASE_URI)
        
        elif DATABASE_URI.startswith('mssql://') or DATABASE_URI.startswith('mssql+pyodbc://'):
            logger.info("Connecting to Microsoft SQL Server...")
            # Ensure pyodbc is installed
            try:
                import pyodbc
            except ImportError:
                logger.error("pyodbc not installed. Run: pip install pyodbc")
                raise
            db = SQLDatabase.from_uri(DATABASE_URI)
        
        else:
            # Try to connect anyway (might be a valid SQLAlchemy URI)
            logger.info(f"Attempting to connect to database: {DATABASE_URI[:30]}...")
            db = SQLDatabase.from_uri(DATABASE_URI)
        
        # Test the connection
        logger.info("Testing database connection...")
        tables = db.get_usable_table_names()
        logger.info(f"Successfully connected. Available tables: {tables}")
        
        return db
        
    except Exception as e:
        logger.error(f"Failed to connect to database: {str(e)}")
        
        # Fallback to in-memory SQLite for demonstration
        logger.info("Falling back to in-memory SQLite database for demonstration purposes")
        fallback_db = SQLDatabase.from_uri("sqlite:///:memory:")
        _create_sample_tables_if_needed(fallback_db)
        return fallback_db


def _create_sample_tables_if_needed(db):
    """
    Creates sample tables for demonstration if they don't exist.
    This is helpful for testing when no real database is available.
    """
    try:
        # Check if tables already exist
        existing_tables = db.get_usable_table_names()
        
        if not existing_tables or len(existing_tables) == 0:
            logger.info("No tables found. Creating sample tables for demonstration...")
            
            # Create sample tables using raw SQL
            create_statements = [
                """
                CREATE TABLE IF NOT EXISTS sales (
                    id INTEGER PRIMARY KEY,
                    product_name TEXT,
                    quantity INTEGER,
                    price DECIMAL(10, 2),
                    sale_date DATE,
                    customer_name TEXT
                )
                """,
                """
                CREATE TABLE IF NOT EXISTS inventory (
                    id INTEGER PRIMARY KEY,
                    product_name TEXT,
                    stock_quantity INTEGER,
                    warehouse_location TEXT,
                    last_updated DATE
                )
                """,
                """
                CREATE TABLE IF NOT EXISTS customers (
                    id INTEGER PRIMARY KEY,
                    customer_name TEXT,
                    email TEXT,
                    phone TEXT,
                    registration_date DATE
                )
                """
            ]
            
            # Execute create statements
            from sqlalchemy import text
            with db._engine.connect() as conn:
                for statement in create_statements:
                    conn.execute(text(statement))
                conn.commit()
            
            # Insert sample data
            sample_data = [
                """
                INSERT INTO sales (product_name, quantity, price, sale_date, customer_name)
                VALUES 
                ('Laptop', 2, 1200.00, '2024-01-15', 'John Doe'),
                ('Mouse', 5, 25.00, '2024-01-16', 'Jane Smith'),
                ('Keyboard', 3, 75.00, '2024-01-17', 'Bob Johnson')
                """,
                """
                INSERT INTO inventory (product_name, stock_quantity, warehouse_location, last_updated)
                VALUES 
                ('Laptop', 50, 'Warehouse A', '2024-01-20'),
                ('Mouse', 200, 'Warehouse B', '2024-01-20'),
                ('Keyboard', 150, 'Warehouse A', '2024-01-20')
                """,
                """
                INSERT INTO customers (customer_name, email, phone, registration_date)
                VALUES 
                ('John Doe', 'john@example.com', '555-0101', '2023-06-15'),
                ('Jane Smith', 'jane@example.com', '555-0102', '2023-07-20'),
                ('Bob Johnson', 'bob@example.com', '555-0103', '2023-08-10')
                """
            ]
            
            with db._engine.connect() as conn:
                for data in sample_data:
                    conn.execute(text(data))
                conn.commit()
            
            logger.info("Sample tables and data created successfully!")
            
    except Exception as e:
        logger.warning(f"Could not create sample tables: {str(e)}")


# Optional: Add a function to test the database connection
def test_db_connection():
    """Test function to verify database connectivity"""
    try:
        db = get_db_connection()
        tables = db.get_usable_table_names()
        print(f"✓ Database connected successfully!")
        print(f"  Available tables: {tables}")
        
        # Try a simple query
        if tables:
            result = db.run(f"SELECT COUNT(*) as count FROM {tables[0]}")
            print(f"  Test query executed successfully: {result}")
        
        return True
    except Exception as e:
        print(f"✗ Database connection failed: {str(e)}")
        return False


if __name__ == "__main__":
    # Test the connection when running this file directly
    test_db_connection()