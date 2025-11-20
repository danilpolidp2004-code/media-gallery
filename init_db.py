# init_db.py
import os
import sys
from datetime import datetime, timedelta
from random import randint, choice, uniform
from faker import Faker

# Добавляем текущую директорию в путь для импорта
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from models import Base, Photo, Video, Book, UserDocument, Character, Review, get_db
from models import character_photos, character_videos, character_books

# Инициализация Faker для генерации тестовых данных
fake = Faker('ru_RU')

# URL базы данных
DATABASE_URL = "sqlite:///./media_gallery.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Создаем сессию
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_tables():
    """Создание всех таблиц в базе данных"""
    print("🔄 Создание таблиц в базе данных...")
    Base.metadata.create_all(bind=engine)
    print("✅ Таблицы успешно созданы!")

def create_indexes():
    """Создание индексов для оптимизации запросов"""
    print("🔄 Создание индексов...")
    
    with engine.connect() as conn:
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_review_media_composite 
            ON reviews (media_type, media_id);
        """))
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_photo_title 
            ON photos (title);
        """))
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_video_title 
            ON videos (title);
        """))
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_book_title 
            ON books (title);
        """))
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_document_title 
            ON user_documents (title);
        """))
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_character_name 
            ON characters (name);
        """))
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_book_author 
            ON books (author);
        """))
        conn.commit()
    
    print("✅ Индексы успешно созданы!")

def generate_photos(session, count=20):
    """Генерация тестовых фотографий"""
    print(f"🔄 Генерация {count} фотографий...")
    
    photos = []
    for i in range(1, count + 1):
        photo = Photo(
            title=fake.catch_phrase() if i % 3 == 0 else f"Фотография {i}",
            description=fake.text(max_nb_chars=200) if i % 2 == 0 else None,
            file_path=f"/uploads/photos/photo_{i}.jpg",
            file_size=randint(500000, 5000000),
            file_type="image/jpeg",
            width=choice([800, 1024, 1920, 2560]),
            height=choice([600, 768, 1080, 1440]),
            created_at=fake.date_time_between(start_date="-1y", end_date="now")
        )
        photos.append(photo)
        session.add(photo)
    
    session.commit()
    print(f"✅ Создано {len(photos)} фотографий")
    return photos

def generate_videos(session, count=15):
    """Генерация тестовых видео"""
    print(f"🔄 Генерация {count} видео...")
    
    videos = []
    for i in range(1, count + 1):
        video = Video(
            title=fake.sentence(nb_words=4) if i % 4 == 0 else f"Видео {i}",
            description=fake.text(max_nb_chars=300) if i % 3 == 0 else None,
            file_path=f"/uploads/videos/video_{i}.mp4",
            file_size=randint(50000000, 500000000),
            file_type="video/mp4",
            width=choice([640, 1280, 1920]),
            height=choice([480, 720, 1080]),
            duration=uniform(30.0, 1800.0),
            created_at=fake.date_time_between(start_date="-8m", end_date="now")
        )
        videos.append(video)
        session.add(video)
    
    session.commit()
    print(f"✅ Создано {len(videos)} видео")
    return videos

def generate_books(session, count=15):
    """Генерация тестовых книг"""
    print(f"🔄 Генерация {count} книг...")
    
    books = []
    for i in range(1, count + 1):
        book = Book(
            title=fake.catch_phrase() if i % 3 == 0 else f"Книга {i}",
            author=fake.name(),
            description=fake.text(max_nb_chars=400) if i % 2 == 0 else None,
            file_path=f"/uploads/books/book_{i}.pdf",
            file_size=randint(1000000, 20000000),
            file_format=choice(["PDF", "EPUB", "DOCX", "FB2"]),
            page_count=randint(50, 800),
            created_at=fake.date_time_between(start_date="-2y", end_date="now")
        )
        books.append(book)
        session.add(book)
    
    session.commit()
    print(f"✅ Создано {len(books)} книг")
    return books

def generate_documents(session, count=10):
    """Генерация тестовых документов"""
    print(f"🔄 Генерация {count} документов...")
    
    documents = []
    for i in range(1, count + 1):
        document = UserDocument(
            title=fake.sentence(nb_words=3) if i % 3 == 0 else f"Документ {i}",
            description=fake.text(max_nb_chars=150) if i % 2 == 0 else None,
            file_path=f"/uploads/documents/doc_{i}.pdf",
            file_size=randint(100000, 5000000),
            review=fake.text(max_nb_chars=100) if i % 4 == 0 else None,
            created_at=fake.date_time_between(start_date="-6m", end_date="now")
        )
        documents.append(document)
        session.add(document)
    
    session.commit()
    print(f"✅ Создано {len(documents)} документов")
    return documents

def generate_characters(session):
    """Генерация тестовых персонажей"""
    print("🔄 Генерация персонажей...")
    
    characters_data = [
        {"name": "Гарри Поттер", "description": "Мальчик, который выжил"},
        {"name": "Шерлок Холмс", "description": "Знаменитый детектив с Бейкер-стрит"},
        {"name": "Дарт Вейдер", "description": "Темный лорд Ситхов"},
        {"name": "Джеймс Бонд", "description": "Агент 007"},
        {"name": "Лара Крофт", "description": "Искательница приключений"},
        {"name": "Тони Старк", "description": "Железный человек"},
        {"name": "Джон Сноу", "description": "Король Севера"},
        {"name": "Ариа Старк", "description": "Бесстрашная воительница"}
    ]
    
    characters = []
    for char_data in characters_data:
        character = Character(
            name=char_data["name"],
            description=char_data["description"],
            created_at=fake.date_time_between(start_date="-5y", end_date="now")
        )
        characters.append(character)
        session.add(character)
    
    session.commit()
    print(f"✅ Создано {len(characters)} персонажей")
    return characters

def create_relationships(session, photos, videos, books, characters):
    """Создание связей между персонажами и медиа"""
    print("🔄 Создание связей между персонажами и медиа...")
    
    # Связываем персонажей с фотографиями
    for character in characters:
        character_photos_count = randint(2, 5)
        selected_photos = fake.random_elements(elements=photos, length=character_photos_count, unique=True)
        for photo in selected_photos:
            photo.characters.append(character)
    
    # Связываем персонажей с видео
    for character in characters:
        character_videos_count = randint(1, 3)
        selected_videos = fake.random_elements(elements=videos, length=character_videos_count, unique=True)
        for video in selected_videos:
            video.characters.append(character)
    
    # Связываем персонажей с книгами
    for character in characters:
        character_books_count = randint(1, 4)
        selected_books = fake.random_elements(elements=books, length=character_books_count, unique=True)
        for book in selected_books:
            book.characters.append(character)
    
    session.commit()
    print("✅ Связи между персонажами и медиа созданы!")

def generate_reviews(session, photos, videos, books, documents):
    """Генерация тестовых рецензий"""
    print("🔄 Генерация рецензий...")
    
    reviews = []
    
    # Рецензии на фотографии
    for photo in photos[:15]:
        if randint(1, 3) == 1:
            review = Review(
                media_type='photo',
                media_id=photo.id,
                photo_id=photo.id,
                rating=randint(1, 10),
                comment=fake.text(max_nb_chars=100),
                created_at=fake.date_time_between(start_date=photo.created_at, end_date="now")
            )
            reviews.append(review)
            session.add(review)
    
    # Рецензии на видео
    for video in videos[:10]:
        if randint(1, 3) == 1:
            review = Review(
                media_type='video',
                media_id=video.id,
                video_id=video.id,
                rating=randint(1, 10),
                comment=fake.text(max_nb_chars=120),
                created_at=fake.date_time_between(start_date=video.created_at, end_date="now")
            )
            reviews.append(review)
            session.add(review)
    
    # Рецензии на книги
    for book in books[:12]:
        if randint(1, 2) == 1:
            review = Review(
                media_type='book',
                media_id=book.id,
                book_id=book.id,
                rating=randint(1, 10),
                comment=fake.text(max_nb_chars=150),
                created_at=fake.date_time_between(start_date=book.created_at, end_date="now")
            )
            reviews.append(review)
            session.add(review)
    
    # Рецензии на документы
    for doc in documents[:5]:
        if randint(1, 4) == 1:
            review = Review(
                media_type='document',
                media_id=doc.id,
                user_document_id=doc.id,
                rating=randint(1, 10),
                comment=fake.text(max_nb_chars=80),
                created_at=fake.date_time_between(start_date=doc.created_at, end_date="now")
            )
            reviews.append(review)
            session.add(review)
    
    session.commit()
    print(f"✅ Создано {len(reviews)} рецензий")
    return reviews

def fill_test_data():
    """Основная функция заполнения базы тестовыми данными"""
    print("🚀 Начало заполнения базы тестовыми данными...")
    
    session = SessionLocal()
    
    try:
        photos = generate_photos(session, 20)
        videos = generate_videos(session, 15)
        books = generate_books(session, 15)
        documents = generate_documents(session, 10)
        characters = generate_characters(session)
        
        create_relationships(session, photos, videos, books, characters)
        reviews = generate_reviews(session, photos, videos, books, documents)
        
        print("\n🎉 База данных успешно заполнена тестовыми данными!")
        print("\n📊 Статистика:")
        print(f"   📷 Фотографии: {len(photos)}")
        print(f"   🎥 Видео: {len(videos)}")
        print(f"   📚 Книги: {len(books)}")
        print(f"   📄 Документы: {len(documents)}")
        print(f"   👤 Персонажи: {len(characters)}")
        print(f"   ⭐ Рецензии: {len(reviews)}")
        
    except Exception as e:
        session.rollback()
        print(f"❌ Ошибка при заполнении базы данных: {e}")
        raise
    finally:
        session.close()

def main():
    """Основная функция инициализации"""
    print("=" * 50)
    print("ИНИЦИАЛИЗАЦИЯ БАЗЫ ДАННЫХ МЕДИАГАЛЕРЕИ")
    print("=" * 50)
    
    create_tables()
    create_indexes()
    fill_test_data()
    
    print("\n" + "=" * 50)
    print("✅ ИНИЦИАЛИЗАЦИЯ УСПЕШНО ЗАВЕРШЕНА!")
    print("=" * 50)
    print("\nДля запуска приложения выполните:")
    print("python app.py")

if __name__ == "__main__":
    main()
