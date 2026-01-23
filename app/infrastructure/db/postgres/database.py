"""Синхронный хелпер для работы с БД и управлением сессиями."""
from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker


class DatabaseHelper:
    """Синхронный хелпер для работы с БД и управлением сессиями."""

    def __init__(self, database_url: str):
        self.database_url = database_url.replace("postgresql+asyncpg://", "postgresql://")

        self.engine = None
        self.session_factory = None
        self.Base = declarative_base()

    def connect(self):
        """Создает подключение и инициализирует пул соединений."""
        if self.engine:
            return  # уже инициализирован

        self.engine = create_engine(
            self.database_url,
            echo=False,
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,
            pool_recycle=3600,
            pool_timeout=30
        )
        self.session_factory = sessionmaker(
            self.engine,
            expire_on_commit=False,
            class_=Session
        )

    @contextmanager
    def session_only(self) -> Generator[Session, None, None]:
        """Контекстный менеджер для работы с сессией без автоматического коммита."""
        with self.session_factory() as session:
            try:
                yield session
            except Exception:
                session.rollback()
                raise

    @contextmanager
    def transaction(self) -> Generator[Session, None, None]:
        """Контекстный менеджер с автоматическим коммитом."""
        with self.session_factory() as session:
            try:
                yield session
                session.commit()
            except Exception:
                session.rollback()
                raise

    def close(self):
        """Закрывает соединения и пул."""
        if self.engine:
            self.engine.dispose()
            self.engine = None
            self.session_factory = None

