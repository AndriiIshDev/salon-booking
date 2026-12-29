import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.environ["DATABASE_URL"])

if __name__ == "__main__":
    with engine.connect() as connection:
        print(connection.execute(text("SELECT current_database()")).scalar())