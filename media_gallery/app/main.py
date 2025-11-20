# Импорт необходимых библиотек и модулей
import json
from typing import Dict, Any
from fastapi import FastAPI, Request, Depends, HTTPException, File, UploadFile, Form
from fastapi.templating import Jinja2Templates  # Для работы с HTML шаблонами
from fastapi.staticfiles import StaticFiles     # Для обслуживания статических файлов (CSS, JS)
from fastapi.responses import HTMLResponse, RedirectResponse  # Типы HTTP ответов
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import shutil
from pathlib import Path

# Импорт собственных модулей приложения
from . import models, schemas, crud
from .database import SessionLocal, engine, get_db

# Создание всех таблиц в базе данных при запуске приложения
# Base.metadata.create_all автоматически создает таблицы на основе SQLAlchemy моделей
models.Base.metadata.create_all(bind=engine)

# Создание экземпляра FastAPI приложения
app = FastAPI(title="Media Gallery", version="1.0.0")

# Настройка системы шаблонов Jinja2
# directory="app/templates" - указывает папку с HTML шаблонами
templates = Jinja2Templates(directory="app/templates")

# Монтирование статических файлов (CSS, JavaScript, изображения)
# Все файлы из папки "static" будут доступны по URL /static/*
app.mount("/static", StaticFiles(directory="static"), name="static")

# Создание директории для загружаемых файлов
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)  # exist_ok=True - не вызывает ошибку если папка уже существует

# =============================================================================
# FRONTEND ROUTES - Маршруты для веб-интерфейса
# =============================================================================

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Главная страница приложения"""
    # TemplateResponse рендерит HTML шаблон с переданными данными
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/photos", response_class=HTMLResponse)
async def read_photos(request: Request, db: Session = Depends(get_db)):
    """Страница со списком фотографий"""
    # Depends(get_db) - внедрение зависимости сессии БД
    photos = crud.get_photos(db)  # Получение всех фото через CRUD
    return templates.TemplateResponse("photos.html", {
        "request": request, 
        "photos": photos  # Передача данных в шаблон
    })

# Аналогичные маршруты для других сущностей...
@app.get("/videos", response_class=HTMLResponse)
async def read_videos(request: Request, db: Session = Depends(get_db)):
    videos = crud.get_videos(db)
    return templates.TemplateResponse("videos.html", {"request": request, "videos": videos})

@app.get("/books", response_class=HTMLResponse)
async def read_books(request: Request, db: Session = Depends(get_db)):
    books = crud.get_books(db)
    return templates.TemplateResponse("books.html", {"request": request, "books": books})

@app.get("/documents", response_class=HTMLResponse)
async def read_documents(request: Request, db: Session = Depends(get_db)):
    documents = crud.get_documents(db)
    return templates.TemplateResponse("documents.html", {"request": request, "documents": documents})

@app.get("/characters", response_class=HTMLResponse)
async def read_characters(request: Request, db: Session = Depends(get_db)):
    characters = crud.get_characters(db)
    return templates.TemplateResponse("characters.html", {"request": request, "characters": characters})

@app.get("/reviews", response_class=HTMLResponse)
async def read_reviews(request: Request, db: Session = Depends(get_db)):
    reviews = crud.get_reviews(db)
    return templates.TemplateResponse("reviews.html", {"request": request, "reviews": reviews})

# =============================================================================
# API ROUTES - REST API endpoints для CRUD операций
# =============================================================================

# ==================== ФОТОГРАФИИ ====================
@app.post("/api/v1/photos/", response_model=schemas.Photo)
def create_photo(photo: schemas.PhotoCreate, db: Session = Depends(get_db)):
    """Создание новой фотографии через API"""
    # response_model=schemas.Photo - автоматическая валидация и сериализация ответа
    return crud.create_photo(db=db, photo=photo)

@app.get("/api/v1/photos/", response_model=List[schemas.Photo])
def read_photos(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Получение списка фотографий с пагинацией"""
    # skip и limit - параметры пагинации из query string
    photos = crud.get_photos(db, skip=skip, limit=limit)
    return photos

@app.get("/api/v1/photos/{photo_id}", response_model=schemas.Photo)
def read_photo(photo_id: int, db: Session = Depends(get_db)):
    """Получение одной фотографии по ID"""
    db_photo = crud.get_photo(db, photo_id=photo_id)
    if db_photo is None:
        # HTTPException для возврата ошибок клиенту
        raise HTTPException(status_code=404, detail="Photo not found")
    return db_photo

@app.put("/api/v1/photos/{photo_id}", response_model=schemas.Photo)
def update_photo(photo_id: int, photo: schemas.PhotoUpdate, db: Session = Depends(get_db)):
    """Обновление фотографии по ID"""
    db_photo = crud.update_photo(db, photo_id=photo_id, photo_update=photo)
    if db_photo is None:
        raise HTTPException(status_code=404, detail="Photo not found")
    return db_photo

@app.delete("/api/v1/photos/{photo_id}")
def delete_photo(photo_id: int, db: Session = Depends(get_db)):
    """Удаление фотографии по ID"""
    success = crud.delete_photo(db, photo_id=photo_id)
    if not success:
        raise HTTPException(status_code=404, detail="Photo not found")
    return {"message": "Photo deleted successfully"}

# ==================== ВИДЕО ====================
# Аналогичные эндпоинты для видео (структура повторяется для каждой сущности)
@app.post("/api/v1/videos/", response_model=schemas.Video)
def create_video(video: schemas.VideoCreate, db: Session = Depends(get_db)):
    return crud.create_video(db=db, video=video)

@app.get("/api/v1/videos/", response_model=List[schemas.Video])
def read_videos(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    videos = crud.get_videos(db, skip=skip, limit=limit)
    return videos

@app.get("/api/v1/videos/{video_id}", response_model=schemas.Video)
def read_video(video_id: int, db: Session = Depends(get_db)):
    db_video = crud.get_video(db, video_id=video_id)
    if db_video is None:
        raise HTTPException(status_code=404, detail="Video not found")
    return db_video

@app.put("/api/v1/videos/{video_id}", response_model=schemas.Video)
def update_video(video_id: int, video: schemas.VideoUpdate, db: Session = Depends(get_db)):
    db_video = crud.update_video(db, video_id=video_id, video_update=video)
    if db_video is None:
        raise HTTPException(status_code=404, detail="Video not found")
    return db_video

@app.delete("/api/v1/videos/{video_id}")
def delete_video(video_id: int, db: Session = Depends(get_db)):
    success = crud.delete_video(db, video_id=video_id)
    if not success:
        raise HTTPException(status_code=404, detail="Video not found")
    return {"message": "Video deleted successfully"}

# ==================== КНИГИ ====================
@app.post("/api/v1/books/", response_model=schemas.Book)
def create_book(book: schemas.BookCreate, db: Session = Depends(get_db)):
    return crud.create_book(db=db, book=book)

@app.get("/api/v1/books/", response_model=List[schemas.Book])
def read_books(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    books = crud.get_books(db, skip=skip, limit=limit)
    return books

@app.get("/api/v1/books/{book_id}", response_model=schemas.Book)
def read_book(book_id: int, db: Session = Depends(get_db)):
    db_book = crud.get_book(db, book_id=book_id)
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return db_book

@app.put("/api/v1/books/{book_id}", response_model=schemas.Book)
def update_book(book_id: int, book: schemas.BookUpdate, db: Session = Depends(get_db)):
    db_book = crud.update_book(db, book_id=book_id, book_update=book)
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return db_book

@app.delete("/api/v1/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    success = crud.delete_book(db, book_id=book_id)
    if not success:
        raise HTTPException(status_code=404, detail="Book not found")
    return {"message": "Book deleted successfully"}

# ==================== ДОКУМЕНТЫ ====================
@app.post("/api/v1/documents/", response_model=schemas.UserDocument)
def create_document(document: schemas.UserDocumentCreate, db: Session = Depends(get_db)):
    return crud.create_document(db=db, document=document)

@app.get("/api/v1/documents/", response_model=List[schemas.UserDocument])
def read_documents(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    documents = crud.get_documents(db, skip=skip, limit=limit)
    return documents

@app.get("/api/v1/documents/{document_id}", response_model=schemas.UserDocument)
def read_document(document_id: int, db: Session = Depends(get_db)):
    db_document = crud.get_document(db, document_id=document_id)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return db_document

@app.put("/api/v1/documents/{document_id}", response_model=schemas.UserDocument)
def update_document(document_id: int, document: schemas.UserDocumentUpdate, db: Session = Depends(get_db)):
    db_document = crud.update_document(db, document_id=document_id, document_update=document)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return db_document

@app.delete("/api/v1/documents/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    success = crud.delete_document(db, document_id=document_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"message": "Document deleted successfully"}

# ==================== ПЕРСОНАЖИ ====================
@app.post("/api/v1/characters/", response_model=schemas.Character)
def create_character(character: schemas.CharacterCreate, db: Session = Depends(get_db)):
    return crud.create_character(db=db, character=character)

@app.get("/api/v1/characters/", response_model=List[schemas.Character])
def read_characters(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    characters = crud.get_characters(db, skip=skip, limit=limit)
    return characters

@app.get("/api/v1/characters/{character_id}", response_model=schemas.Character)
def read_character(character_id: int, db: Session = Depends(get_db)):
    db_character = crud.get_character(db, character_id=character_id)
    if db_character is None:
        raise HTTPException(status_code=404, detail="Character not found")
    return db_character

@app.put("/api/v1/characters/{character_id}", response_model=schemas.Character)
def update_character(character_id: int, character: schemas.CharacterUpdate, db: Session = Depends(get_db)):
    db_character = crud.update_character(db, character_id=character_id, character_update=character)
    if db_character is None:
        raise HTTPException(status_code=404, detail="Character not found")
    return db_character

@app.delete("/api/v1/characters/{character_id}")
def delete_character(character_id: int, db: Session = Depends(get_db)):
    success = crud.delete_character(db, character_id=character_id)
    if not success:
        raise HTTPException(status_code=404, detail="Character not found")
    return {"message": "Character deleted successfully"}

# ==================== РЕЦЕНЗИИ ====================
@app.post("/api/v1/reviews/", response_model=schemas.Review)
def create_review(review: schemas.ReviewCreate, db: Session = Depends(get_db)):
    return crud.create_review(db=db, review=review)

@app.get("/api/v1/reviews/", response_model=List[schemas.Review])
def read_reviews(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    reviews = crud.get_reviews(db, skip=skip, limit=limit)
    return reviews

@app.get("/api/v1/reviews/{review_id}", response_model=schemas.Review)
def read_review(review_id: int, db: Session = Depends(get_db)):
    db_review = crud.get_review(db, review_id=review_id)
    if db_review is None:
        raise HTTPException(status_code=404, detail="Review not found")
    return db_review

@app.put("/api/v1/reviews/{review_id}", response_model=schemas.Review)
def update_review(review_id: int, review: schemas.ReviewUpdate, db: Session = Depends(get_db)):
    db_review = crud.update_review(db, review_id=review_id, review_update=review)
    if db_review is None:
        raise HTTPException(status_code=404, detail="Review not found")
    return db_review

@app.delete("/api/v1/reviews/{review_id}")
def delete_review(review_id: int, db: Session = Depends(get_db)):
    success = crud.delete_review(db, review_id=review_id)
    if not success:
        raise HTTPException(status_code=404, detail="Review not found")
    return {"message": "Review deleted successfully"}

# =============================================================================
# SPECIAL ENDPOINTS - Специальные эндпоинты
# =============================================================================

@app.post("/upload/")
async def upload_file(
    file: UploadFile = File(...),        # Обязательный файл
    media_type: str = Form(...),         # Тип медиа из формы
    title: str = Form(...),              # Название из формы
    description: Optional[str] = Form(None),  # Описание (опционально)
    db: Session = Depends(get_db)
):
    """Эндпоинт для загрузки файлов"""
    # Сохранение файла на сервере
    file_path = UPLOAD_DIR / file.filename
    with open(file_path, "wb") as buffer:
        # Копирование содержимого загруженного файла в локальный файл
        shutil.copyfileobj(file.file, buffer)
    
    # Получение размера файла
    file_size = file_path.stat().st_size
    
    # Создание записи в БД в зависимости от типа медиа
    if media_type == "photo":
        media_data = schemas.PhotoCreate(
            title=title,
            description=description,
            file_path=str(file_path),
            file_size=file_size,
            file_type=file.content_type,  # MIME-тип из заголовков файла
            width=800,   # Значения по умолчанию
            height=600
        )
        return crud.create_photo(db=db, photo=media_data)
    elif media_type == "video":
        media_data = schemas.VideoCreate(
            title=title,
            description=description,
            file_path=str(file_path),
            file_size=file_size,
            file_type=file.content_type,
            width=1920,
            height=1080,
            duration=0.0  # Значение по умолчанию
        )
        return crud.create_video(db=db, video=media_data)
    elif media_type == "book":
        media_data = schemas.BookCreate(
            title=title,
            author="Unknown",  # Автор по умолчанию
            description=description,
            file_path=str(file_path),
            file_size=file_size,
            file_format=file.filename.split('.')[-1].upper(),  # Расширение файла
            page_count=None
        )
        return crud.create_book(db=db, book=media_data)
    elif media_type == "document":
        media_data = schemas.UserDocumentCreate(
            title=title,
            description=description,
            file_path=str(file_path),
            file_size=file_size,
            review=None
        )
        return crud.create_document(db=db, document=media_data)
    
    # Если тип медиа не распознан - возвращаем ошибку
    raise HTTPException(status_code=400, detail="Invalid media type")

@app.get("/api/v1/stats/")
def get_stats(db: Session = Depends(get_db)):
    """Получение статистики по медиагалерее"""
    stats = {
        "photos": db.query(models.Photo).count(),
        "videos": db.query(models.Video).count(),
        "books": db.query(models.Book).count(),
        "documents": db.query(models.UserDocument).count(),
        "characters": db.query(models.Character).count(),
        "reviews": db.query(models.Review).count(),
    }
    return stats

@app.get("/search")
async def search_media(
    request: Request,
    q: str = "",              # Поисковый запрос
    media_type: str = "",     # Фильтр по типу медиа
    db: Session = Depends(get_db)
):
    """Поиск медиа по запросу"""
    results = {}
    
    # Если запрос пустой - показываем пустую страницу поиска
    if not q:
        return templates.TemplateResponse("search.html", {
            "request": request,
            "results": results,
            "query": q
        })
    
    # Поиск фотографий (если не указан тип или тип = photo)
    if not media_type or media_type == "photo":
        photos = db.query(models.Photo).filter(
            models.Photo.title.contains(q) | 
            models.Photo.description.contains(q)
        ).all()
        results["photos"] = photos
    
    # Поиск видео
    if not media_type or media_type == "video":
        videos = db.query(models.Video).filter(
            models.Video.title.contains(q) | 
            models.Video.description.contains(q)
        ).all()
        results["videos"] = videos
    
    # Поиск книг (по названию, автору или описанию)
    if not media_type or media_type == "book":
        books = db.query(models.Book).filter(
            models.Book.title.contains(q) | 
            models.Book.author.contains(q) |
            models.Book.description.contains(q)
        ).all()
        results["books"] = books
    
    # Возврат результатов в шаблон поиска
    return templates.TemplateResponse("search.html", {
        "request": request,
        "results": results,
        "query": q,
        "media_type": media_type
    })

# Точка входа для запуска приложения
if __name__ == "__main__":
    import uvicorn
    # Запуск сервера Uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)  # Доступно со всех интерфейсов