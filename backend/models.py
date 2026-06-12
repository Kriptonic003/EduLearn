import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Date, ForeignKey, Text
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    # Relationships
    tracks = relationship("UserTrack", back_populates="user", cascade="all, delete-orphan")
    lesson_progress = relationship("UserLessonProgress", back_populates="user", cascade="all, delete-orphan")
    module_progress = relationship("UserModuleProgress", back_populates="user", cascade="all, delete-orphan")


class Track(Base):
    __tablename__ = "tracks"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(Text, nullable=True)
    
    # Relationships
    modules = relationship("Module", back_populates="track", order_by="Module.order_index", cascade="all, delete-orphan")
    user_tracks = relationship("UserTrack", back_populates="track")


class Module(Base):
    __tablename__ = "modules"
    
    id = Column(Integer, primary_key=True, index=True)
    track_id = Column(Integer, ForeignKey("tracks.id"), nullable=False)
    name = Column(String, nullable=False)
    order_index = Column(Integer, nullable=False)
    
    # Relationships
    track = relationship("Track", back_populates="modules")
    lessons = relationship("Lesson", back_populates="module", order_by="Lesson.order_index", cascade="all, delete-orphan")
    quiz = relationship("Quiz", back_populates="module", uselist=False, cascade="all, delete-orphan")
    user_module_progress = relationship("UserModuleProgress", back_populates="module", cascade="all, delete-orphan")


class Lesson(Base):
    __tablename__ = "lessons"
    
    id = Column(Integer, primary_key=True, index=True)
    module_id = Column(Integer, ForeignKey("modules.id"), nullable=False)
    name = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    order_index = Column(Integer, nullable=False)  # 1 to 5
    
    # Relationships
    module = relationship("Module", back_populates="lessons")
    user_lesson_progress = relationship("UserLessonProgress", back_populates="lesson", cascade="all, delete-orphan")


class Quiz(Base):
    __tablename__ = "quizzes"
    
    id = Column(Integer, primary_key=True, index=True)
    module_id = Column(Integer, ForeignKey("modules.id"), nullable=False)
    question_json = Column(Text, nullable=False)  # JSON-string of list of questions
    
    # Relationships
    module = relationship("Module", back_populates="quiz")


class UserTrack(Base):
    __tablename__ = "user_tracks"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    track_id = Column(Integer, ForeignKey("tracks.id"), nullable=False)
    enrolled_at = Column(DateTime, default=datetime.datetime.utcnow)
    streak = Column(Integer, default=0)
    last_active_date = Column(Date, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="tracks")
    track = relationship("Track", back_populates="user_tracks")


class UserLessonProgress(Base):
    __tablename__ = "user_lesson_progress"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=False)
    is_completed = Column(Boolean, default=False)
    is_unlocked = Column(Boolean, default=False)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="lesson_progress")
    lesson = relationship("Lesson", back_populates="user_lesson_progress")


class UserModuleProgress(Base):
    __tablename__ = "user_module_progress"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    module_id = Column(Integer, ForeignKey("modules.id"), nullable=False)
    is_completed = Column(Boolean, default=False)
    is_unlocked = Column(Boolean, default=False)
    quiz_score = Column(Integer, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="module_progress")
    module = relationship("Module", back_populates="user_module_progress")
