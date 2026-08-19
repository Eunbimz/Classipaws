import sys
import os

# Add the parent directory to sys.path so we can import 'app'
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, Base
from app.models.user import User
from app.models.prediction import PredictionHistory

def drop_tables():
    print("Dropping all database tables...")
    Base.metadata.drop_all(bind=engine)
    print("Done. Tables will be recreated on next FastAPI startup.")

if __name__ == "__main__":
    drop_tables()
