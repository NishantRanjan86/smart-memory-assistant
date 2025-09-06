from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Project(Base):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False, unique=True)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    memories = relationship("Memory", back_populates="project", cascade="all, delete-orphan")

class Memory(Base):
    __tablename__ = "memories"
    
    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    memory_type = Column(String(50), nullable=False)  # code_pattern, solution, preference, context
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    importance_score = Column(Integer, default=5)  # 1-10 scale
    tags = Column(JSON)  # List of tags
    source_platform = Column(String(50), default="streamlit")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="memories")

    def __repr__(self):
        return f"<Memory(id={self.id}, title='{self.title}', type='{self.memory_type}')>"
