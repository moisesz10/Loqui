import os
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings

connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(settings.DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)

if settings.DATABASE_URL.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    # Restringe permissões do arquivo SQLite local para leitura/escrita exclusiva do dono (0600)
    _sqlite_path_str = settings.DATABASE_URL.removeprefix("sqlite:///")
    if _sqlite_path_str and _sqlite_path_str != ":memory:":
        _sqlite_file = Path(_sqlite_path_str)
        if _sqlite_file.is_file():
            try:
                os.chmod(_sqlite_file, 0o600)
            except OSError:
                pass

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
