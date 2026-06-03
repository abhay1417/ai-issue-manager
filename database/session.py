from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Swapped to SQLite to completely avoid MySQL connection issues!
    db_url: str = "sqlite:///./ai_issue_manager.db"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()

SQLALCHEMY_DATABASE_URL = settings.db_url

# check_same_thread=False is needed for SQLite
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
