# Импорты необходимых библиотек и модулей
from sqlalchemy import create_engine, text  # create_engine для подключения к БД, text для SQL запросов
from sqlalchemy.orm import sessionmaker     # Для создания сессий БД
from datetime import datetime               # Для работы с датой и временем
import random                               # Для генерации случайных данных
from faker import Faker                    # Для генерации фейковых данных

# Импорт моделей БД и настроек подключения из нашего приложения
from app.models import Base, Photo, Video, Book, UserDocument, Character, Review
from app.database import engine, SessionLocal

# Инициализация Faker с русской локалью для генерации данных на русском языке
fake = Faker('ru_RU')

def create_tables():
    """Создание всех таблиц в базе данных"""
    # Base.metadata.create_all автоматически создает все таблицы на основе моделей SQLAlchemy
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully")

def create_indexes():
    """Создание индексов в базе данных для ускорения запросов"""
    with engine.connect() as conn:
        # Составной индекс для таблицы reviews по media_type и media_id
        # Ускоряет поиск рецензий по типу медиа и его ID
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_review_media_composite 
            ON reviews (media_type, media_id);
        """))
        
        # Индексы для полей title в различных таблицах
        # Ускоряют поиск и сортировку по названиям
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
        
        # Индекс для поиска персонажей по имени
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_character_name 
            ON characters (name);
        """))
        
        # Фиксируем изменения в БД
        conn.commit()
    print("Indexes created successfully")

def fill_test_data():
    """Заполнение базы данных тестовыми данными"""
    # Создаем сессию для работы с БД
    db = SessionLocal()
    
    try:
        # Создание тестовых фотографий
        photos = []
        for i in range(1, 21):  # Создаем 20 фотографий
            photo = Photo(
                title=f"Тестовое фото {i}",  # Название с номером
                description=fake.text(max_nb_chars=100),  # Случайное описание длиной до 100 символов
                file_path=f"/uploads/photo_{i}.jpg",  # Путь к файлу
                file_size=1024 * random.randint(100, 5000),  # Случайный размер файла в байтах
                file_type="image/jpeg",  # MIME-тип
                width=random.choice([800, 1024, 1920]),  # Случайная ширина
                height=random.choice([600, 768, 1080]),  # Случайная высота
                created_at=fake.date_time_this_year()  # Случайная дата в текущем году
            )
            photos.append(photo)
            db.add(photo)  # Добавляем фото в сессию
        
        # Создание тестовых видео (аналогично фотографиям)
        videos = []
        for i in range(1, 21):
            video = Video(
                title=f"Тестовое видео {i}",
                description=fake.text(max_nb_chars=100),
                file_path=f"/uploads/video_{i}.mp4",
                file_size=1024 * 1024 * random.randint(10, 500),  # Размер в мегабайтах
                file_type="video/mp4",
                width=1920,  # Фиксированное разрешение
                height=1080,
                duration=random.uniform(30, 600),  # Случайная длительность от 30 сек до 10 мин
                created_at=fake.date_time_this_year()
            )
            videos.append(video)
            db.add(video)
        
        # Создание тестовых книг
        books = []
        for i in range(1, 21):
            book = Book(
                title=fake.catch_phrase(),  # Случайная фраза-название
                author=fake.name(),  # Случайное имя автора
                description=fake.text(max_nb_chars=200),  # Более длинное описание
                file_path=f"/uploads/book_{i}.pdf",
                file_size=1024 * random.randint(100, 5000),
                file_format=random.choice(["PDF", "EPUB", "DOCX"]),  # Случайный формат
                page_count=random.randint(50, 500),  # Случайное количество страниц
                created_at=fake.date_time_this_year()
            )
            books.append(book)
            db.add(book)
        
        # Создание пользовательских документов
        documents = []
        for i in range(1, 21):
            document = UserDocument(
                title=f"Документ {i}",
                description=fake.text(max_nb_chars=100),
                file_path=f"/uploads/document_{i}.pdf",
                file_size=1024 * random.randint(10, 1000),  # Меньший размер файла
                review=fake.text(max_nb_chars=50),  # Случайная рецензия/заметка
                created_at=fake.date_time_this_year()
            )
            documents.append(document)
            db.add(document)
        
        # Сохраняем все созданные объекты в БД
        db.commit()
        
        # Создание персонажей
        characters = []
        character_names = ["Гарри Поттер", "Гермиона Грейнджер", "Рон Уизли", "Альбус Дамблдор", "Северус Снегг"]
        
        for name in character_names:
            character = Character(
                name=name,
                description=fake.text(max_nb_chars=150)  # Описание персонажа
            )
            characters.append(character)
            db.add(character)
        
        db.commit()
        
        # Создание связей многие-ко-многим между персонажами и медиа
        characters[0].photos.extend(photos[:5])  # Гарри Поттер связан с первыми 5 фото
        characters[1].photos.extend(photos[5:10])  # Гермиона связана со следующими 5 фото
        characters[0].videos.extend(videos[:3])   # Гарри Поттер связан с первыми 3 видео
        characters[0].books.extend(books[:2])     # Гарри Поттер связан с первыми 2 книгами
        
        # Создание рецензий
        for i in range(20):  # 20 случайных рецензий
            review = Review(
                media_type=random.choice(['photo', 'video', 'book', 'document']),  # Случайный тип медиа
                media_id=random.randint(1, 20),  # Случайный ID медиа (1-20)
                rating=random.randint(1, 10),    # Случайная оценка от 1 до 10
                comment=fake.text(max_nb_chars=100),  # Случайный комментарий
                created_at=fake.date_time_this_year()
            )
            db.add(review)
        
        # Фиксируем все изменения
        db.commit()
        print("Test data created successfully")
        
    except Exception as e:
        # В случае ошибки откатываем изменения
        print(f"Error creating test data: {e}")
        db.rollback()
    finally:
        # Всегда закрываем сессию
        db.close()

if __name__ == "__main__":
    # Основная последовательность инициализации БД
    create_tables()      # 1. Создаем таблицы
    create_indexes()     # 2. Создаем индексы
    fill_test_data()     # 3. Заполняем тестовыми данными
    print("Database initialization completed!")