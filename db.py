from sqlalchemy import create_engine, Column, Integer, String, text
from sqlalchemy.orm import declarative_base, sessionmaker
from config import DB_URL

# -----------------------------
# STEP 1: DB Setup
# -----------------------------
engine = create_engine(DB_URL)
Base = declarative_base()
SessionLocal = sessionmaker(bind=engine)

class Person(Base):
    __tablename__ = "people"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    age = Column(Integer)
    city = Column(String)

# Create tables (run only once, no need to insert sample rows every time)
Base.metadata.create_all(engine)
