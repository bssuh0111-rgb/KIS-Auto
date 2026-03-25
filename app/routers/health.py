from __future__ import annotations

from fastapi import APIRouter

from app.config import settings
from app.core.time_utils import kst_now, utc_now
from app.db import test_db_connection

router = APIRouter(tags=["health"])


@router.get("/healthz")
def healthz() -> dict:
    """Render Health Check용 엔드포인트.

    여기서 DB 연결도 같이 확인합니다.
    """
    db_ok = False
    try:
        db_ok = test_db_connection()
    except Exception:
        db_ok = False

    return {
        "status": "ok" if db_ok else "degraded",
        "db_ok": db_ok,
        "app_env": settings.APP_ENV,
        "kis_env": settings.KIS_ENV,
        "execution_mode": settings.EXECUTION_MODE,
        "trading_enabled": settings.TRADING_ENABLED,
        "kst_now": kst_now().isoformat(),
        "utc_now": utc_now().isoformat(),
    }
