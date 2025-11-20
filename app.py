# app.py
from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form, Query
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.requests import Request
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import shutil
from pathlib import Path

from models import get_db, Photo, Video, Book, UserDocument, Character, Review
import schemas
import crud

# Создаем приложение FastAPI
app = FastAPI(
    title="Медиагалерея API",
    description="Веб-приложение для управления медиаконтентом",
    version="1.0.0"
)

# Создаем папки если их нет
Path("uploads").mkdir(exist_ok=True)
Path("uploads/photos").mkdir(exist_ok=True)
Path("uploads/videos").mkdir(exist_ok=True)
Path("uploads/books").mkdir(exist_ok=True)
Path("uploads/documents").mkdir(exist_ok=True)
Path("static").mkdir(exist_ok=True)
Path("templates").mkdir(exist_ok=True)

# Настраиваем статические файлы и шаблоны
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Вспомогательные функции
def save_upload_file(upload_file: UploadFile, destination: Path) -> str:
    try:
        with destination.open("wb") as buffer:
            shutil.copyfileobj(upload_file.file, buffer)
    finally:
        upload_file.file.close()
    return str(destination)

def get_file_size(file_path: str) -> int:
    return os.path.getsize(file_path)

from fastapi import Request
from sqlalchemy.orm import Session

# Добавьте этот импорт если его нет
@app.get("/web/", response_class=HTMLResponse)
async def web_home(request: Request, db: Session = Depends(get_db)):
    stats = {
        "total_photos": db.query(Photo).count(),
        "total_videos": db.query(Video).count(),
        "total_books": db.query(Book).count(),
        "total_documents": db.query(UserDocument).count(),
        "total_characters": db.query(Character).count(),
        "total_reviews": db.query(Review).count(),
    }
    return templates.TemplateResponse("index.html", {"request": request, "stats": stats})

# Корневой эндпоинт
@app.get("/")
async def root():
    return {"message": "Добро пожаловать в Медиагалерею API!", "version": "1.0.0"}

# Эндпоинты для Photo
@app.post("/api/v1/photos/", response_model=schemas.Photo)
async def create_photo(
    title: str = Form(...),
    description: Optional[str] = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Сохраняем файл
    file_path = f"uploads/photos/{file.filename}"
    saved_path = save_upload_file(file, Path(file_path))
    file_size = get_file_size(saved_path)
    
    # Создаем объект фото
    photo_data = schemas.PhotoCreate(
        title=title,
        description=description,
        file_path=file_path,
        file_size=file_size
    )
    
    return crud.photo.create(db=db, obj_in=photo_data)

@app.get("/api/v1/photos/", response_model=List[schemas.Photo])
def read_photos(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    photos = crud.photo.get_multi(db, skip=skip, limit=limit)
    return photos

@app.get("/api/v1/photos/{photo_id}", response_model=schemas.Photo)
def read_photo(photo_id: int, db: Session = Depends(get_db)):
    db_photo = crud.photo.get(db, id=photo_id)
    if db_photo is None:
        raise HTTPException(status_code=404, detail="Фото не найдено")
    return db_photo

@app.put("/api/v1/photos/{photo_id}", response_model=schemas.Photo)
def update_photo(
    photo_id: int,
    photo_update: schemas.PhotoUpdate,
    db: Session = Depends(get_db)
):
    db_photo = crud.photo.get(db, id=photo_id)
    if db_photo is None:
        raise HTTPException(status_code=404, detail="Фото не найдено")
    return crud.photo.update(db=db, db_obj=db_photo, obj_in=photo_update)

@app.delete("/api/v1/photos/{photo_id}")
def delete_photo(photo_id: int, db: Session = Depends(get_db)):
    db_photo = crud.photo.get(db, id=photo_id)
    if db_photo is None:
        raise HTTPException(status_code=404, detail="Фото не найдено")
    crud.photo.delete(db=db, id=photo_id)
    return {"message": "Фото удалено"}

# Эндпоинты для Video
@app.post("/api/v1/videos/", response_model=schemas.Video)
async def create_video(
    title: str = Form(...),
    description: Optional[str] = Form(None),
    duration: float = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    file_path = f"uploads/videos/{file.filename}"
    saved_path = save_upload_file(file, Path(file_path))
    file_size = get_file_size(saved_path)
    
    video_data = schemas.VideoCreate(
        title=title,
        description=description,
        duration=duration,
        file_path=file_path,
        file_size=file_size
    )
    
    return crud.video.create(db=db, obj_in=video_data)

@app.get("/api/v1/videos/", response_model=List[schemas.Video])
def read_videos(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    videos = crud.video.get_multi(db, skip=skip, limit=limit)
    return videos

@app.get("/api/v1/videos/{video_id}", response_model=schemas.Video)
def read_video(video_id: int, db: Session = Depends(get_db)):
    db_video = crud.video.get(db, id=video_id)
    if db_video is None:
        raise HTTPException(status_code=404, detail="Видео не найдено")
    return db_video

# Эндпоинты для Book
@app.post("/api/v1/books/", response_model=schemas.Book)
async def create_book(
    title: str = Form(...),
    author: str = Form(...),
    description: Optional[str] = Form(None),
    page_count: Optional[int] = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    file_path = f"uploads/books/{file.filename}"
    saved_path = save_upload_file(file, Path(file_path))
    file_size = get_file_size(saved_path)
    
    book_data = schemas.BookCreate(
        title=title,
        author=author,
        description=description,
        page_count=page_count,
        file_path=file_path,
        file_size=file_size,
        file_format=file.filename.split('.')[-1].upper()
    )
    
    return crud.book.create(db=db, obj_in=book_data)

@app.get("/api/v1/books/", response_model=List[schemas.Book])
def read_books(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    books = crud.book.get_multi(db, skip=skip, limit=limit)
    return books

@app.get("/api/v1/books/{book_id}", response_model=schemas.Book)
def read_book(book_id: int, db: Session = Depends(get_db)):
    db_book = crud.book.get(db, id=book_id)
    if db_book is None:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    return db_book

# Эндпоинты для UserDocument
@app.post("/api/v1/documents/", response_model=schemas.UserDocument)
async def create_document(
    title: str = Form(...),
    description: Optional[str] = Form(None),
    review: Optional[str] = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    file_path = f"uploads/documents/{file.filename}"
    saved_path = save_upload_file(file, Path(file_path))
    file_size = get_file_size(saved_path)
    
    document_data = schemas.UserDocumentCreate(
        title=title,
        description=description,
        review=review,
        file_path=file_path,
        file_size=file_size
    )
    
    return crud.user_document.create(db=db, obj_in=document_data)

@app.get("/api/v1/documents/", response_model=List[schemas.UserDocument])
def read_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    documents = crud.user_document.get_multi(db, skip=skip, limit=limit)
    return documents

# Эндпоинты для Character
@app.post("/api/v1/characters/", response_model=schemas.Character)
def create_character(
    character: schemas.CharacterCreate,
    db: Session = Depends(get_db)
):
    return crud.character.create(db=db, obj_in=character)

@app.get("/api/v1/characters/", response_model=List[schemas.Character])
def read_characters(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    characters = crud.character.get_multi(db, skip=skip, limit=limit)
    return characters

@app.get("/api/v1/characters/{character_id}", response_model=schemas.CharacterWithMedia)
def read_character(character_id: int, db: Session = Depends(get_db)):
    db_character = crud.character.get_with_media(db, character_id=character_id)
    if db_character is None:
        raise HTTPException(status_code=404, detail="Персонаж не найден")
    return db_character

# Эндпоинты для Review
@app.post("/api/v1/reviews/", response_model=schemas.Review)
def create_review(
    review: schemas.ReviewCreate,
    db: Session = Depends(get_db)
):
    try:
        return crud.review.create(db=db, obj_in=review)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/v1/reviews/", response_model=List[schemas.Review])
def read_reviews(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    reviews = crud.review.get_multi(db, skip=skip, limit=limit)
    return reviews

@app.get("/api/v1/reviews/{media_type}/{media_id}", response_model=schemas.Review)
def read_review_for_media(
    media_type: str,
    media_id: int,
    db: Session = Depends(get_db)
):
    db_review = crud.review.get_by_media(db, media_type=media_type, media_id=media_id)
    if db_review is None:
        raise HTTPException(status_code=404, detail="Рецензия не найдена")
    return db_review

# Специальные эндпоинты
@app.get("/api/v1/search/")
def search_media(
    q: str = Query(..., min_length=1),
    db: Session = Depends(get_db)
):
    results = {
        "photos": crud.photo.get_multi_by_title(db, title=q),
        "videos": [],  # Можно добавить поиск по видео
        "books": crud.book.get_multi_by_author(db, author=q),
        "characters": crud.character.get_multi(db)  # Базовый поиск
    }
    return results

@app.get("/api/v1/statistics/")
def get_statistics(db: Session = Depends(get_db)):
    stats = {
        "total_photos": db.query(Photo).count(),
        "total_videos": db.query(Video).count(),
        "total_books": db.query(Book).count(),
        "total_documents": db.query(UserDocument).count(),
        "total_characters": db.query(Character).count(),
        "total_reviews": db.query(Review).count(),
    }
    return stats

# Веб-интерфейс
@app.get("/web/", response_class=HTMLResponse)
async def web_home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/web/photos", response_class=HTMLResponse)
async def web_photos(request: Request, db: Session = Depends(get_db)):
    photos = crud.photo.get_multi(db)
    return templates.TemplateResponse("photos.html", {"request": request, "photos": photos})

@app.get("/web/videos", response_class=HTMLResponse)
async def web_videos(request: Request, db: Session = Depends(get_db)):
    videos = crud.video.get_multi(db)
    return templates.TemplateResponse("videos.html", {"request": request, "videos": videos})

@app.get("/web/books", response_class=HTMLResponse)
async def web_books(request: Request, db: Session = Depends(get_db)):
    books = crud.book.get_multi(db)
    return templates.TemplateResponse("books.html", {"request": request, "books": books})

# Запуск приложения
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
