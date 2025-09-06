from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config.settings import settings
from database.models import Base
import os

class DatabaseManager:
    def __init__(self):
        # Ensure database directory exists
        db_path = settings.DATABASE_URL.replace('sqlite:///', '')
        db_dir = os.path.dirname(db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
            
        self.engine = create_engine(
            settings.DATABASE_URL,
            echo=False,  # Set to True for SQL debugging
            connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
        )
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def create_tables(self):
        """Create all database tables"""
        Base.metadata.create_all(bind=self.engine)
        print("✅ Database tables created successfully")
    
    def get_session(self):
        """Get database session - use with context manager"""
        db = self.SessionLocal()
        try:
            yield db
        finally:
            db.close()
    
    def get_db_session(self):
        """Get database session - manual close required"""
        return self.SessionLocal()
    
    def drop_tables(self):
        """Drop all database tables (for testing)"""
        Base.metadata.drop_all(bind=self.engine)

# Global instance
db_manager = DatabaseManager()
