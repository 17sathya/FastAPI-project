from sqlalchemy import create_engine #type:ignore

from models import metadata

engine=create_engine("sqlite:///./todos.db")
metadata.create_all(engine)

print("Database and tables created successfully.")