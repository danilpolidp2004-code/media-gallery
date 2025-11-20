# crud.py
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional, Type, TypeVar, Generic
from models import Photo, Video, Book, UserDocument, Character, Review
import schemas

ModelType = TypeVar('ModelType')

class CRUDBase(Generic[ModelType]):
    def __init__(self, model: Type[ModelType]):
        self.model = model

    def get(self, db: Session, id: int) -> Optional[ModelType]:
        return db.query(self.model).filter(self.model.id == id).first()

    def get_multi(self, db: Session, skip: int = 0, limit: int = 100) -> List[ModelType]:
        return db.query(self.model).offset(skip).limit(limit).all()

    def create(self, db: Session, obj_in: schemas.BaseModel) -> ModelType:
        obj_in_data = obj_in.model_dump()
        db_obj = self.model(**obj_in_data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(self, db: Session, db_obj: ModelType, obj_in: schemas.BaseModel) -> ModelType:
        update_data = obj_in.model_dump(exclude_unset=True)
        for field in update_data:
            setattr(db_obj, field, update_data[field])
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def delete(self, db: Session, id: int) -> ModelType:
        obj = db.query(self.model).filter(self.model.id == id).first()
        db.delete(obj)
        db.commit()
        return obj

# CRUD операции для Photo
class CRUDPhoto(CRUDBase[Photo]):
    def create_with_owner(self, db: Session, obj_in: schemas.PhotoCreate) -> Photo:
        obj_in_data = obj_in.model_dump()
        db_obj = self.model(**obj_in_data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_multi_by_title(self, db: Session, title: str, skip: int = 0, limit: int = 100) -> List[Photo]:
        return db.query(self.model).filter(self.model.title.contains(title)).offset(skip).limit(limit).all()

# CRUD операции для Video
class CRUDVideo(CRUDBase[Video]):
    def get_multi_by_duration(self, db: Session, min_duration: float, max_duration: float, skip: int = 0, limit: int = 100) -> List[Video]:
        return db.query(self.model).filter(
            and_(self.model.duration >= min_duration, self.model.duration <= max_duration)
        ).offset(skip).limit(limit).all()

# CRUD операции для Book
class CRUDBook(CRUDBase[Book]):
    def get_multi_by_author(self, db: Session, author: str, skip: int = 0, limit: int = 100) -> List[Book]:
        return db.query(self.model).filter(self.model.author.contains(author)).offset(skip).limit(limit).all()

# CRUD операции для UserDocument
class CRUDUserDocument(CRUDBase[UserDocument]):
    def get_multi_with_review(self, db: Session, skip: int = 0, limit: int = 100) -> List[UserDocument]:
        return db.query(self.model).filter(self.model.review.isnot(None)).offset(skip).limit(limit).all()

# CRUD операции для Character
class CRUDCharacter(CRUDBase[Character]):
    def add_photo_to_character(self, db: Session, character_id: int, photo_id: int) -> Character:
        character = self.get(db, character_id)
        photo = db.query(Photo).filter(Photo.id == photo_id).first()
        if character and photo:
            character.photo_refs.append(photo)
            db.commit()
            db.refresh(character)
        return character

    def add_video_to_character(self, db: Session, character_id: int, video_id: int) -> Character:
        character = self.get(db, character_id)
        video = db.query(Video).filter(Video.id == video_id).first()
        if character and video:
            character.video_refs.append(video)
            db.commit()
            db.refresh(character)
        return character

    def add_book_to_character(self, db: Session, character_id: int, book_id: int) -> Character:
        character = self.get(db, character_id)
        book = db.query(Book).filter(Book.id == book_id).first()
        if character and book:
            character.book_refs.append(book)
            db.commit()
            db.refresh(character)
        return character

    def get_with_media(self, db: Session, character_id: int) -> Optional[Character]:
        character = db.query(self.model).filter(self.model.id == character_id).first()
        if character:
            # Явно загружаем связанные медиа
            character.photos = character.photo_refs
            character.videos = character.video_refs
            character.books = character.book_refs
        return character

# CRUD операции для Review
class CRUDReview(CRUDBase[Review]):
    def create(self, db: Session, obj_in: schemas.ReviewCreate) -> Review:
        # Проверяем, что рецензия для этого медиа еще не существует
        existing_review = db.query(self.model).filter(
            and_(self.model.media_type == obj_in.media_type, self.model.media_id == obj_in.media_id)
        ).first()
        
        if existing_review:
            raise ValueError(f"Review already exists for {obj_in.media_type} with id {obj_in.media_id}")
        
        obj_in_data = obj_in.model_dump()
        
        # Устанавливаем соответствующий foreign key в зависимости от типа медиа
        if obj_in.media_type == schemas.MediaType.PHOTO:
            obj_in_data['photo_id'] = obj_in.media_id
        elif obj_in.media_type == schemas.MediaType.VIDEO:
            obj_in_data['video_id'] = obj_in.media_id
        elif obj_in.media_type == schemas.MediaType.BOOK:
            obj_in_data['book_id'] = obj_in.media_id
        elif obj_in.media_type == schemas.MediaType.DOCUMENT:
            obj_in_data['user_document_id'] = obj_in.media_id
        
        db_obj = self.model(**obj_in_data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_by_media(self, db: Session, media_type: str, media_id: int) -> Optional[Review]:
        return db.query(self.model).filter(
            and_(self.model.media_type == media_type, self.model.media_id == media_id)
        ).first()

    def get_multi_by_media_type(self, db: Session, media_type: str, skip: int = 0, limit: int = 100) -> List[Review]:
        return db.query(self.model).filter(self.model.media_type == media_type).offset(skip).limit(limit).all()

# Создаем экземпляры CRUD классов
photo = CRUDPhoto(Photo)
video = CRUDVideo(Video)
book = CRUDBook(Book)
user_document = CRUDUserDocument(UserDocument)
character = CRUDCharacter(Character)
review = CRUDReview(Review)
