
from .connection import Base, engine
from . import models


def initialize_database():
    Base.metadata.create_all(bind=engine)
    print("CityPulse database initialized successfully.")


if __name__ == "__main__":
    initialize_database()
