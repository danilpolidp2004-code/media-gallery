# Импорт необходимых компонентов Pydantic
from pydantic import BaseModel, validator  # BaseModel - базовый класс, validator - для кастомной валидации
from typing import Optional, List          # Аннотации типов для необязательных полей и списков
from datetime import datetime              # Для работы с датой и временем

# =============================================================================
# PHOTO SCHEMAS - Схемы для работы с фотографиями
# =============================================================================

class PhotoBase(BaseModel):
    """Базовая схема с общими полями для фотографий"""
    title: str                    # Обязательное поле - название
    description: Optional[str] = None  # Необязательное поле с значением по умолчанию None
    file_path: str               # Путь к файлу
    file_size: int               # Размер файла в байтах
    file_type: str               # MIME-тип
    width: int                   # Ширина изображения
    height: int                  # Высота изображения

class PhotoCreate(PhotoBase):
    """Схема для создания новой фотографии"""
    # Наследует все поля от PhotoBase без изменений
    pass

class PhotoUpdate(BaseModel):
    """Схема для обновления фотографии"""
    # Только те поля, которые можно обновлять
    # Все поля необязательные для частичного обновления (PATCH)
    title: Optional[str] = None
    description: Optional[str] = None

class Photo(PhotoBase):
    """Схема для возврата фотографии (включает все поля)"""
    id: int                      # ID из базы данных
    created_at: datetime         # Дата создания
    
    class Config:
        # Включение режима ORM позволяет Pydantic читать данные из SQLAlchemy моделей
        orm_mode = True

# =============================================================================
# VIDEO SCHEMAS - Схемы для работы с видео (аналогично фотографиям)
# =============================================================================

class VideoBase(BaseModel):
    title: str
    description: Optional[str] = None
    file_path: str
    file_size: int
    file_type: str
    width: int
    height: int
    duration: float              # Длительность видео в секундах

class VideoCreate(VideoBase):
    """Создание видео - наследует все поля базовой схемы"""
    pass

class VideoUpdate(BaseModel):
    """Обновление видео - только изменяемые поля"""
    title: Optional[str] = None
    description: Optional[str] = None

class Video(VideoBase):
    """Полная схема видео для ответа API"""
    id: int
    created_at: datetime
    
    class Config:
        orm_mode = True

# =============================================================================
# BOOK SCHEMAS - Схемы для работы с книгами
# =============================================================================

class BookBase(BaseModel):
    title: str
    author: str                  # Автор книги (обязательное поле)
    description: Optional[str] = None
    file_path: str
    file_size: int
    file_format: str             # Формат файла (PDF, EPUB и т.д.)
    page_count: Optional[int] = None  # Количество страниц (необязательно)

class BookCreate(BookBase):
    pass

class BookUpdate(BaseModel):
    """Обновление книги - больше полей чем у фото/видео"""
    title: Optional[str] = None
    author: Optional[str] = None      # Можно изменить автора
    description: Optional[str] = None
    page_count: Optional[int] = None  # Можно изменить количество страниц

class Book(BookBase):
    id: int
    created_at: datetime
    
    class Config:
        orm_mode = True

# =============================================================================
# USER DOCUMENT SCHEMAS - Схемы для пользовательских документов
# =============================================================================

class UserDocumentBase(BaseModel):
    title: str
    description: Optional[str] = None
    file_path: str
    file_size: int
    review: Optional[str] = None      # Рецензия/заметка пользователя

class UserDocumentCreate(UserDocumentBase):
    pass

class UserDocumentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    review: Optional[str] = None      # Можно обновить рецензию

class UserDocument(UserDocumentBase):
    id: int
    created_at: datetime
    
    class Config:
        orm_mode = True

# =============================================================================
# CHARACTER SCHEMAS - Схемы для работы с персонажами
# =============================================================================

class CharacterBase(BaseModel):
    name: str
    description: Optional[str] = None

class CharacterCreate(CharacterBase):
    pass

class CharacterUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

class Character(CharacterBase):
    id: int
    # Включаем связанные объекты для полного представления персонажа
    photos: List[Photo] = []     # Список связанных фотографий
    videos: List[Video] = []     # Список связанных видео
    books: List[Book] = []       # Список связанных книг
    
    class Config:
        orm_mode = True

# =============================================================================
# REVIEW SCHEMAS - Схемы для работы с рецензиями
# =============================================================================

class ReviewBase(BaseModel):
    media_type: str              # Тип медиа: 'photo', 'video', 'book', 'document'
    media_id: int                # ID медиа-объекта
    rating: int                  # Оценка
    comment: Optional[str] = None  # Комментарий

class ReviewCreate(ReviewBase):
    """Схема создания рецензии с кастомной валидацией"""
    
    @validator('rating')
    def rating_must_be_between_1_and_10(cls, v):
        """
        Валидатор для проверки что оценка в диапазоне 1-10
        Вызывается автоматически при создании/валидации объекта
        """
        if v < 1 or v > 10:
            raise ValueError('Rating must be between 1 and 10')
        return v

class ReviewUpdate(BaseModel):
    """Обновление рецензии - можно изменить только оценку и комментарий"""
    rating: Optional[int] = None
    comment: Optional[str] = None

class Review(ReviewBase):
    id: int
    created_at: datetime
    
    class Config:
        orm_mode = True