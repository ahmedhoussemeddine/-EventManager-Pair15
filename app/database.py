import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


def build_database_url() -> str:
    """Resolve database URL from PostgreSQL env vars or fall back to SQLite."""
    explicit_url = os.getenv("DATABASE_URL")
    if explicit_url:
        return explicit_url

    db_host = os.getenv("POSTGRES_HOST")
    if db_host:
        db_user = os.getenv("POSTGRES_USER", "postgres")
        db_pass = os.getenv("POSTGRES_PASSWORD", "dbpass123")
        db_name = os.getenv("POSTGRES_DB", "eventsdb")
        return f"postgresql://{db_user}:{db_pass}@{db_host}:5432/{db_name}"

    data_dir = os.getenv("SQLITE_DATA_DIR")
    if data_dir:
        os.makedirs(data_dir, exist_ok=True)
        return f"sqlite:///{data_dir}/events.db"

    return "sqlite:///./events.db"


def create_db_engine(database_url: str):
    """Create a SQLAlchemy engine with dialect-appropriate connection arguments."""
    connect_args = (
        {"check_same_thread": False}
        if database_url.startswith("sqlite")
        else {}
    )
    return create_engine(database_url, connect_args=connect_args)


SQLALCHEMY_DATABASE_URL = build_database_url()
DATABASE_URL = SQLALCHEMY_DATABASE_URL

engine = create_db_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
