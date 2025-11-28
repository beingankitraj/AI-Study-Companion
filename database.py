from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    performances = relationship("Performance", back_populates="user")

class Question(Base):
    __tablename__ = 'questions'
    id = Column(Integer, primary_key=True)
    content = Column(Text, nullable=False)
    question_type = Column(String, nullable=False) # 'flashcard', 'quiz'
    answer = Column(Text, nullable=False)
    difficulty = Column(Float, default=1.0) # 1.0 is standard
    created_at = Column(DateTime, default=datetime.utcnow)

class Performance(Base):
    __tablename__ = 'performances'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    question_id = Column(Integer, ForeignKey('questions.id'))
    is_correct = Column(Integer, nullable=False) # 1 for correct, 0 for incorrect
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="performances")
    question = relationship("Question")

def init_db(db_path='sqlite:///study_companion.db'):
    engine = create_engine(db_path)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)
