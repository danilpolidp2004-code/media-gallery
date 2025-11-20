# schemas.py
from pydantic import BaseModel, validator
from typing import Optional, List
from datetime import datetime
from enum import Enum

# Базовые схемы с общими полями
class MediaBase(BaseModel):
    title: str
    description: Optional[str] = None

class MediaCreate(MediaBase):
    pass

class MediaUpdate(MediaBase):
    title: Optional[str] = None

class MediaInDBBase(MediaBase):
    id: int
    file_path: str
    file_size: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Схемы для Photo
class PhotoBase(MediaBase):
    file_type: Optional[str] = "image/jpeg"
    width: Optional[int] = None
    height: Optional[int] = None

class PhotoCreate(PhotoBase):
    pass

class PhotoUpdate(PhotoBase):
    title: Optional[str] = None
    file_type: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None

class Photo(MediaInDBBase):
    file_type: str
    width: int
    height: int
    characters: List['Character'] = []

class PhotoWithReviews(Photo):
    reviews: List['Review'] = []

# Схемы для Video
class VideoBase(MediaBase):
    file_type: Optional[str] = "video/mp4"
    width: Optional[int] = None
    height: Optional[int] = None
    duration: Optional[float] = None

class VideoCreate(VideoBase):
    pass

class VideoUpdate(VideoBase):
    title: Optional[str] = None
    file_type: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None
    duration: Optional[float] = None

class Video(MediaInDBBase):
    file_type: str
    width: int
    height: int
    duration: float
    characters: List['Character'] = []

class VideoWithReviews(Video):
    reviews: List['Review'] = []

# Схемы для Book
class BookBase(MediaBase):
    author: str
    file_format: Optional[str] = "PDF"
    page_count: Optional[int] = None

class BookCreate(BookBase):
    pass

class BookUpdate(BookBase):
    title: Optional[str] = None
    author: Optional[str] = None
    file_format: Optional[str] = None
    page_count: Optional[int] = None

class Book(MediaInDBBase):
    author: str
    file_format: str
    page_count: Optional[int]
    characters: List['Character'] = []

class BookWithReviews(Book):
    reviews: List['Review'] = []

# Схемы для UserDocument
class UserDocumentBase(MediaBase):
    review: Optional[str] = None

class UserDocumentCreate(UserDocumentBase):
    pass

class UserDocumentUpdate(UserDocumentBase):
    title: Optional[str] = None
    review: Optional[str] = None

class UserDocument(MediaInDBBase):
    review: Optional[str]

class UserDocumentWithReviews(UserDocument):
    reviews: List['Review'] = []

# Схемы для Character
class CharacterBase(BaseModel):
    name: str
    description: Optional[str] = None

class CharacterCreate(CharacterBase):
    pass

class CharacterUpdate(CharacterBase):
    name: Optional[str] = None

class Character(BaseModel):
    id: int
    name: str
    description: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class CharacterWithMedia(Character):
    photos: List[Photo] = []
    videos: List[Video] = []
    books: List[Book] = []

# Enum для типов медиа
class MediaType(str, Enum):
    PHOTO = "photo"
    VIDEO = "video"
    BOOK = "book"
    DOCUMENT = "document"

# Схемы для Review
class ReviewBase(BaseModel):
    media_type: MediaType
    media_id: int
    rating: int
    comment: Optional[str] = None

    @validator('rating')
    def validate_rating(cls, v):
        if v < 1 or v > 10:
            raise ValueError('Rating must be between 1 and 10')
        return v

class ReviewCreate(ReviewBase):
    pass

class ReviewUpdate(BaseModel):
    rating: Optional[int] = None
    comment: Optional[str] = None

    @validator('rating')
    def validate_rating(cls, v):
        if v is not None and (v < 1 or v > 10):
            raise ValueError('Rating must be between 1 and 10')
        return v

class Review(BaseModel):
    id: int
    media_type: str
    media_id: int
    rating: int
    comment: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

# Схемы для ответов с пагинацией
class PaginatedResponse(BaseModel):
    items: List[BaseModel]
    total: int
    page: int
    size: int
    pages: int

# Разрешаем forward references для рекурсивных типов
Photo.update_forward_refs()
PhotoWithReviews.update_forward_refs()
Video.update_forward_refs()
VideoWithReviews.update_forward_refs()
Book.update_forward_refs()
BookWithReviews.update_forward_refs()
UserDocument.update_forward_refs()
UserDocumentWithReviews.update_forward_refs()
CharacterWithMedia.update_forward_refs()
