from sqlalchemy import inspect, text

from .connection import Base, engine
from . import models


def add_missing_columns(bind=engine):
    """Upgrade tables created by an older version. Adds columns only; deletes nothing."""
    inspector = inspect(bind)
    with bind.begin() as connection:
        for table in Base.metadata.sorted_tables:
            existing = {c["name"] for c in inspector.get_columns(table.name)}
            for column in table.columns:
                if column.name not in existing:
                    kind = column.type.compile(bind.dialect)
                    connection.execute(text(
                        f'ALTER TABLE {table.name} ADD COLUMN {column.name} {kind}'))


def initialize_database():
    Base.metadata.create_all(bind=engine)
    add_missing_columns()
    print("CityPulse database initialized successfully.")


if __name__ == "__main__":
    initialize_database()
