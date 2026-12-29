
import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Locate the main CityPulse project folder
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Store the database inside the project's database folder
DATABASE_PATH = Path(os.environ.get("CITYPULSE_DB_PATH")
                     or PROJECT_ROOT / "database" / "citypulse.db")

# Create the database folder if it does not exist
DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

# SQLite database connection
DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# Database session for API endpoints
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
