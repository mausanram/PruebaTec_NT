import os
import time
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from dotenv import load_dotenv

# 1. Load environment variables from .env file
load_dotenv()

def get_db_engine() -> Engine:
    """
    Creates and returns a SQLAlchemy connection engine for PostgreSQL.
    
    It implements a simple retry mechanism (exponential backoff strategy)
    to ensure the database is ready before the script attempts to connect,
    which is critical in Dockerized environments where the DB container
    might take longer to start than the application container.

    Return:
        Engine: The SQLAlchemy engine object ready for transactions.
    """

    # 2. Retrieve credentials securely from environment variables
    # We use defaults to prevent immediate crashes if .env is missing locally
    user = os.getenv("DB_USER", "admin")
    password = os.getenv("DB_PASSWORD", "secure_password_123")
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("DB_NAME", "companies_db")

    # 3. Construct the Connection String
    # Syntax: dialect+driver://user:password@host:port/dbname
    db_url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db_name}"

    # 4. Retry Logic (Vital for orchestration)
    retries = 5
    while retries > 0:
        try:
            # Create the engine. 
            # echo=False prevents raw SQL logging in console
            engine = create_engine(db_url, echo=False)
            
            # Test the connection
            with engine.connect() as conn:
                print("Database connection established SUCCESSFULLY.")
            
            # If successful, return the engine object
            return engine
            
        except Exception as e:
            # If connection fails, wait and retry
            print(f"Waiting for database... ({5 - retries}/5)")
            print(f"   Error details: {e}")
            time.sleep(5)
            retries -= 1
    
    # 5. Fail if the database is unreachable after all attempts
    raise Exception("COULD NOT connect to the database after maximum retries.")