import psycopg2
from dotenv import load_dotenv
import os
from pathlib import Path

# Load .env from project root explicitly
load_dotenv(dotenv_path=Path(__file__).parent.parent / '.env')

def get_connection():
    print(f"Connecting as user: {os.getenv('DB_USER')}")
    print(f"Password loaded: {'Yes' if os.getenv('DB_PASSWORD') else 'No'}")
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )
    return conn