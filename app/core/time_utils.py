from __future__ import annotations

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from app.config import settings


def kst_now() -> datetime:
    """한국시간 현재 시각 반환.

    Render는 내부적으로 UTC 기준으로 동작하는 경우가 많으므로,
    화면/로그/시장판단은 반드시 Asia/Seoul 기준으로 맞춰줍니다.
    """
    return datetime.now(ZoneInfo(settings.APP_TIMEZONE))


def utc_now() -> datetime:
    return datetime.now(timezone.utc)
