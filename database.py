# Database setup for SQLAlchemy and FastAPI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Database connection URL for PostgreSQL
SQLALCHEMY_DATABASE_URL = 'postgresql://postgres.vfmqjcxhrncbczmavurm:Ismail180162192@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres'

engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autoflush=False, autocommit=False, bind=engine)

# Base class for model classes
Base = declarative_base()

