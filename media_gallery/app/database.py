# Импорт необходимых компонентов из SQLAlchemy
from sqlalchemy import create_engine  # Для создания движка подключения к БД
from sqlalchemy.orm import sessionmaker  # Для создания фабрики сессий

# URL подключения к базе данных SQLite
# Формат: "sqlite:///./media_gallery.db"
# - sqlite:/// - протокол для SQLite
# - ./media_gallery.db - путь к файлу базы данных (в текущей директории)
SQLALCHEMY_DATABASE_URL = "sqlite:///./media_gallery.db"

# Создание движка (engine) для работы с базой данных
# Движок - это основной интерфейс к базе данных, который управляет соединениями
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    # connect_args - дополнительные аргументы для подключения
    # "check_same_thread": False - разрешает использование одного соединения 
    # из разных потоков (необходимо для FastAPI)
    connect_args={"check_same_thread": False}
)

# Создание фабрики сессий (sessionmaker)
# Сессия - это основной способ взаимодействия с БД в SQLAlchemy
SessionLocal = sessionmaker(
    autocommit=False,   # Автоматические коммиты отключены (ручное управление)
    autoflush=False,    # Автоматическая синхронизация с БД отключена
    bind=engine         # Привязка к созданному движку
)

# Функция-генератор для dependency injection в FastAPI
def get_db():
    """
    Генератор сессий базы данных для использования в зависимостях FastAPI.
    
    Используется в эндпоинтах как зависимость:
    @app.get("/items/")
    def read_items(db: Session = Depends(get_db)):
        ...
    
    Особенности:
    - Создает новую сессию для каждого запроса
    - Гарантирует закрытие сессии после завершения запроса
    - Обеспечивает изоляцию между запросами
    """
    # Создаем новую сессию базы данных
    db = SessionLocal()
    try:
        # Возвращаем сессию для использования в эндпоинте
        # yield делает эту функцию генератором, что позволяет использовать
        # её как зависимость в FastAPI с помощью Depends()
        yield db
    finally:
        # Блок finally гарантирует, что сессия будет закрыта
        # даже если в эндпоинте произойдет исключение
        db.close()