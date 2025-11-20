from sqlalchemy import Column, Integer, String, Text, Float, DateTime, Table, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

Base = declarative_base()

# Association tables for many-to-many relationships
photo_character = Table(
    'photo_character', Base.metadata,
    Column('photo_id', Integer, ForeignKey('photos.id')),
    Column('character_id', Integer, ForeignKey('characters.id'))
)

video_character = Table(
    'video_character', Base.metadata,
    Column('video_id', Integer, ForeignKey('videos.id')),
    Column('character_id', Integer, ForeignKey('characters.id'))
)

book_character = Table(
    'book_character', Base.metadata,
    Column('book_id', Integer, ForeignKey('books.id')),
    Column('character_id', Integer, ForeignKey('characters.id'))
)

class Photo(Base):
    __tablename__ = "photos"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(Text, nullable=True)
    file_path = Column(String)
    file_size = Column(Integer)
    file_type = Column(String)
    width = Column(Integer)
    height = Column(Integer)
    created_at = Column(DateTime, default=datetime.now)
    
    characters = relationship("Character", secondary=photo_character, back_populates="photos")

class Video(Base):
    __tablename__ = "videos"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(Text, nullable=True)
    file_path = Column(String)
    file_size = Column(Integer)
    file_type = Column(String)
    width = Column(Integer)
    height = Column(Integer)
    duration = Column(Float)
    created_at = Column(DateTime, default=datetime.now)
    
    characters = relationship("Character", secondary=video_character, back_populates="videos")

class Book(Base):
    __tablename__ = "books"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    author = Column(String)
    description = Column(Text, nullable=True)
    file_path = Column(String)
    file_size = Column(Integer)
    file_format = Column(String)
    page_count = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    
    characters = relationship("Character", secondary=book_character, back_populates="books")

class UserDocument(Base):
    __tablename__ = "user_documents"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(Text, nullable=True)
    file_path = Column(String)
    file_size = Column(Integer)
    review = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.now)

class Character(Base):
    __tablename__ = "characters"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(Text, nullable=True)
    
    photos = relationship("Photo", secondary=photo_character, back_populates="characters")
    videos = relationship("Video", secondary=video_character, back_populates="characters")
    books = relationship("Book", secondary=book_character, back_populates="characters")

class Review(Base):
    __tablename__ = "reviews"
    
    id = Column(Integer, primary_key=True, index=True)
    media_type = Column(String)  # 'photo', 'video', 'book', 'document'
    media_id = Column(Integer)
    rating = Column(Integer)
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.now)

# Create indexes
Index('idx_review_media_composite', Review.media_type, Review.media_id)
Index('idx_photo_title', Photo.title)
Index('idx_video_title', Video.title)
Index('idx_book_title', Book.title)
Index('idx_document_title', UserDocument.title)
Index('idx_character_name', Character.name)