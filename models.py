# models.py
import os
from sqlalchemy import create_engine, Column, Integer, String, Text, Float, DateTime, Boolean, Table, ForeignKey, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from sqlalchemy.sql import func
from datetime import datetime

Base = declarative_base()

# Ассоциативные таблицы
character_photos = Table(
    'character_photos',
    Base.metadata,
    Column('character_id', Integer, ForeignKey('characters.id'), primary_key=True),
    Column('photo_id', Integer, ForeignKey('photos.id'), primary_key=True)
)

character_videos = Table(
    'character_videos',
    Base.metadata,
    Column('character_id', Integer, ForeignKey('characters.id'), primary_key=True),
    Column('video_id', Integer, ForeignKey('videos.id'), primary_key=True)
)

character_books = Table(
    'character_books',
    Base.metadata,
    Column('character_id', Integer, ForeignKey('characters.id'), primary_key=True),
    Column('book_id', Integer, ForeignKey('books.id'), primary_key=True)
)

class Photo(Base):
    __tablename__ = 'photos'
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    file_type = Column(String(100))
    width = Column(Integer)
    height = Column(Integer)
    created_at = Column(DateTime, default=datetime.now)
    
    # Исправленные связи
    characters = relationship("Character", secondary=character_photos, backref="photo_refs")
    reviews = relationship("Review", back_populates="photo", foreign_keys="Review.photo_id", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Photo(id={self.id}, title='{self.title}')>"

class Video(Base):
    __tablename__ = 'videos'
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    file_type = Column(String(100))
    width = Column(Integer)
    height = Column(Integer)
    duration = Column(Float)
    created_at = Column(DateTime, default=datetime.now)
    
    # Исправленные связи
    characters = relationship("Character", secondary=character_videos, backref="video_refs")
    reviews = relationship("Review", back_populates="video", foreign_keys="Review.video_id", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Video(id={self.id}, title='{self.title}')>"

class Book(Base):
    __tablename__ = 'books'
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    author = Column(String(255), nullable=False)
    description = Column(Text)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    file_format = Column(String(50))
    page_count = Column(Integer)
    created_at = Column(DateTime, default=datetime.now)
    
    # Исправленные связи
    characters = relationship("Character", secondary=character_books, backref="book_refs")
    reviews = relationship("Review", back_populates="book", foreign_keys="Review.book_id", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Book(id={self.id}, title='{self.title}', author='{self.author}')>"

class UserDocument(Base):
    __tablename__ = 'user_documents'
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    review = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    
    # Исправленные связи
    reviews = relationship("Review", back_populates="user_document", foreign_keys="Review.user_document_id", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<UserDocument(id={self.id}, title='{self.title}')>"

class Character(Base):
    __tablename__ = 'characters'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return f"<Character(id={self.id}, name='{self.name}')>"

class Review(Base):
    __tablename__ = 'reviews'
    
    id = Column(Integer, primary_key=True, index=True)
    media_type = Column(String(50), nullable=False, index=True)
    media_id = Column(Integer, nullable=False, index=True)
    rating = Column(Integer, nullable=False)
    comment = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    
    # Полиморфные связи
    photo_id = Column(Integer, ForeignKey('photos.id'), nullable=True)
    video_id = Column(Integer, ForeignKey('videos.id'), nullable=True)
    book_id = Column(Integer, ForeignKey('books.id'), nullable=True)
    user_document_id = Column(Integer, ForeignKey('user_documents.id'), nullable=True)
    
    # Отношения с явным указанием foreign_keys
    photo = relationship("Photo", back_populates="reviews", foreign_keys=[photo_id])
    video = relationship("Video", back_populates="reviews", foreign_keys=[video_id])
    book = relationship("Book", back_populates="reviews", foreign_keys=[book_id])
    user_document = relationship("UserDocument", back_populates="reviews", foreign_keys=[user_document_id])
    
    __table_args__ = (
        UniqueConstraint('media_type', 'media_id', name='uq_review_media'),
    )

    def __repr__(self):
        return f"<Review(id={self.id}, media_type='{self.media_type}', rating={self.rating})>"

DATABASE_URL = "sqlite:///./media_gallery.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
