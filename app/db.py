from __future__ import annotations

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.config import settings

# SQLAlchemy 엔진 생성
# pool_pre_ping=True:
#   Render 환경에서 idle connection이 끊겼을 때 재연결 안정성을 높여줍니다.
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    future=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def get_db_session():
    """FastAPI 의존성 또는 일반 서비스 함수에서 사용할 DB 세션 생성기."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def test_db_connection() -> bool:
    """가벼운 DB 연결 확인용 함수."""
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return True
