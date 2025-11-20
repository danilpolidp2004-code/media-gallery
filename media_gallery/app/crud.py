# Импорты необходимых модулей
from sqlalchemy.orm import Session  # Для работы с сессиями БД
from typing import List, Optional   # Аннотации типов для лучшей читаемости кода
from . import models, schemas      # Импорт моделей БД и Pydantic схем

# =============================================================================
# CRUD операции для ФОТОГРАФИЙ (Photo)
# =============================================================================

def get_photos(db: Session, skip: int = 0, limit: int = 100) -> List[models.Photo]:
    """Получить список фотографий с пагинацией"""
    # skip - сколько записей пропустить (для пагинации)
    # limit - максимальное количество возвращаемых записей
    return db.query(models.Photo).offset(skip).limit(limit).all()

def get_photo(db: Session, photo_id: int) -> Optional[models.Photo]:
    """Получить одну фотографию по ID"""
    # filter - фильтрация по ID фотографии
    # first() - возвращает первую найденную запись или None
    return db.query(models.Photo).filter(models.Photo.id == photo_id).first()

def create_photo(db: Session, photo: schemas.PhotoCreate) -> models.Photo:
    """Создать новую фотографию"""
    # **photo.dict() - распаковывает данные из Pydantic схемы в ключевые аргументы
    db_photo = models.Photo(**photo.dict())
    db.add(db_photo)        # Добавляем объект в сессию
    db.commit()             # Фиксируем изменения в БД
    db.refresh(db_photo)    # Обновляем объект из БД (получаем сгенерированный ID и т.д.)
    return db_photo         # Возвращаем созданный объект

def update_photo(db: Session, photo_id: int, photo_update: schemas.PhotoUpdate) -> Optional[models.Photo]:
    """Обновить фотографию по ID"""
    # Находим фотографию для обновления
    db_photo = db.query(models.Photo).filter(models.Photo.id == photo_id).first()
    if db_photo:
        # exclude_unset=True - берем только те поля, которые действительно были переданы
        update_data = photo_update.dict(exclude_unset=True)
        # Обновляем каждое поле объекта
        for field, value in update_data.items():
            setattr(db_photo, field, value)  # Динамически устанавливаем атрибуты
        db.commit()
        db.refresh(db_photo)
    return db_photo  # Возвращаем обновленный объект или None если не найден

def delete_photo(db: Session, photo_id: int) -> bool:
    """Удалить фотографию по ID"""
    db_photo = db.query(models.Photo).filter(models.Photo.id == photo_id).first()
    if db_photo:
        db.delete(db_photo)  # Удаляем объект из сессии
        db.commit()          # Фиксируем удаление в БД
        return True          # Успешное удаление
    return False             # Объект не найден

# =============================================================================
# CRUD операции для ВИДЕО (Video) - АНАЛОГИЧНО ФОТОГРАФИЯМ
# =============================================================================

def get_videos(db: Session, skip: int = 0, limit: int = 100) -> List[models.Video]:
    """Получить список видео с пагинацией"""
    return db.query(models.Video).offset(skip).limit(limit).all()

def get_video(db: Session, video_id: int) -> Optional[models.Video]:
    """Получить одно видео по ID"""
    return db.query(models.Video).filter(models.Video.id == video_id).first()

def create_video(db: Session, video: schemas.VideoCreate) -> models.Video:
    """Создать новое видео"""
    db_video = models.Video(**video.dict())
    db.add(db_video)
    db.commit()
    db.refresh(db_video)
    return db_video

def update_video(db: Session, video_id: int, video_update: schemas.VideoUpdate) -> Optional[models.Video]:
    """Обновить видео по ID"""
    db_video = db.query(models.Video).filter(models.Video.id == video_id).first()
    if db_video:
        update_data = video_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_video, field, value)
        db.commit()
        db.refresh(db_video)
    return db_video

def delete_video(db: Session, video_id: int) -> bool:
    """Удалить видео по ID"""
    db_video = db.query(models.Video).filter(models.Video.id == video_id).first()
    if db_video:
        db.delete(db_video)
        db.commit()
        return True
    return False

# =============================================================================
# CRUD операции для КНИГ (Book) - АНАЛОГИЧНО
# =============================================================================

def get_books(db: Session, skip: int = 0, limit: int = 100) -> List[models.Book]:
    """Получить список книг с пагинацией"""
    return db.query(models.Book).offset(skip).limit(limit).all()

def get_book(db: Session, book_id: int) -> Optional[models.Book]:
    """Получить одну книгу по ID"""
    return db.query(models.Book).filter(models.Book.id == book_id).first()

def create_book(db: Session, book: schemas.BookCreate) -> models.Book:
    """Создать новую книгу"""
    db_book = models.Book(**book.dict())
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

def update_book(db: Session, book_id: int, book_update: schemas.BookUpdate) -> Optional[models.Book]:
    """Обновить книгу по ID"""
    db_book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if db_book:
        update_data = book_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_book, field, value)
        db.commit()
        db.refresh(db_book)
    return db_book

def delete_book(db: Session, book_id: int) -> bool:
    """Удалить книгу по ID"""
    db_book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if db_book:
        db.delete(db_book)
        db.commit()
        return True
    return False

# =============================================================================
# CRUD операции для ДОКУМЕНТОВ (UserDocument) - АНАЛОГИЧНО
# =============================================================================

def get_documents(db: Session, skip: int = 0, limit: int = 100) -> List[models.UserDocument]:
    """Получить список документов с пагинацией"""
    return db.query(models.UserDocument).offset(skip).limit(limit).all()

def get_document(db: Session, document_id: int) -> Optional[models.UserDocument]:
    """Получить один документ по ID"""
    return db.query(models.UserDocument).filter(models.UserDocument.id == document_id).first()

def create_document(db: Session, document: schemas.UserDocumentCreate) -> models.UserDocument:
    """Создать новый документ"""
    db_document = models.UserDocument(**document.dict())
    db.add(db_document)
    db.commit()
    db.refresh(db_document)
    return db_document

def update_document(db: Session, document_id: int, document_update: schemas.UserDocumentUpdate) -> Optional[models.UserDocument]:
    """Обновить документ по ID"""
    db_document = db.query(models.UserDocument).filter(models.UserDocument.id == document_id).first()
    if db_document:
        update_data = document_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_document, field, value)
        db.commit()
        db.refresh(db_document)
    return db_document

def delete_document(db: Session, document_id: int) -> bool:
    """Удалить документ по ID"""
    db_document = db.query(models.UserDocument).filter(models.UserDocument.id == document_id).first()
    if db_document:
        db.delete(db_document)
        db.commit()
        return True
    return False

# =============================================================================
# CRUD операции для ПЕРСОНАЖЕЙ (Character) - АНАЛОГИЧНО
# =============================================================================

def get_characters(db: Session, skip: int = 0, limit: int = 100) -> List[models.Character]:
    """Получить список персонажей с пагинацией"""
    return db.query(models.Character).offset(skip).limit(limit).all()

def get_character(db: Session, character_id: int) -> Optional[models.Character]:
    """Получить одного персонажа по ID"""
    return db.query(models.Character).filter(models.Character.id == character_id).first()

def create_character(db: Session, character: schemas.CharacterCreate) -> models.Character:
    """Создать нового персонажа"""
    db_character = models.Character(**character.dict())
    db.add(db_character)
    db.commit()
    db.refresh(db_character)
    return db_character

def update_character(db: Session, character_id: int, character_update: schemas.CharacterUpdate) -> Optional[models.Character]:
    """Обновить персонажа по ID"""
    db_character = db.query(models.Character).filter(models.Character.id == character_id).first()
    if db_character:
        update_data = character_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_character, field, value)
        db.commit()
        db.refresh(db_character)
    return db_character

def delete_character(db: Session, character_id: int) -> bool:
    """Удалить персонажа по ID"""
    db_character = db.query(models.Character).filter(models.Character.id == character_id).first()
    if db_character:
        db.delete(db_character)
        db.commit()
        return True
    return False

# =============================================================================
# CRUD операции для РЕЦЕНЗИЙ (Review) - АНАЛОГИЧНО
# =============================================================================

def get_reviews(db: Session, skip: int = 0, limit: int = 100) -> List[models.Review]:
    """Получить список рецензий с пагинацией"""
    return db.query(models.Review).offset(skip).limit(limit).all()

def get_review(db: Session, review_id: int) -> Optional[models.Review]:
    """Получить одну рецензию по ID"""
    return db.query(models.Review).filter(models.Review.id == review_id).first()

def create_review(db: Session, review: schemas.ReviewCreate) -> models.Review:
    """Создать новую рецензию"""
    db_review = models.Review(**review.dict())
    db.add(db_review)
    db.commit()
    db.refresh(db_review)
    return db_review

def update_review(db: Session, review_id: int, review_update: schemas.ReviewUpdate) -> Optional[models.Review]:
    """Обновить рецензию по ID"""
    db_review = db.query(models.Review).filter(models.Review.id == review_id).first()
    if db_review:
        update_data = review_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_review, field, value)
        db.commit()
        db.refresh(db_review)
    return db_review

def delete_review(db: Session, review_id: int) -> bool:
    """Удалить рецензию по ID"""
    db_review = db.query(models.Review).filter(models.Review.id == review_id).first()
    if db_review:
        db.delete(db_review)
        db.commit()
        return True
    return False