from __future__ import annotations

import logging
import sys

from app.config import settings


def configure_logging() -> None:
    """애플리케이션 공통 로깅 설정.

    필요 시 수정 위치:
    - 로그 포맷 변경: formatter 부분
    - 로그 레벨 변경: settings.LOG_LEVEL
    """
    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
        force=True,
    )
