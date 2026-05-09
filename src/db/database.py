import os
from dotenv import load_dotenv
load_dotenv() # Load the .env file immediately

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.db.models import Base

# Defaulting to localhost:5433 so it works outside of Docker!
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://admin:password@localhost:5433/codereview_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)