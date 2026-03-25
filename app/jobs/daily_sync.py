from __future__ import annotations

import logging

from app.config import settings
from app.core.logging_utils import configure_logging
from app.core.time_utils import kst_now
from app.db import test_db_connection
from app.services.kis_client import KISClient

configure_logging()
logger = logging.getLogger(__name__)


def main() -> None:
    """일일 시세/잔고 동기화 잡.

    현재 단계:
    - DB 연결 확인
    - KIS 토큰 발급 확인
    - 이후 구현할 처리 순서를 로그로 남김

    추후 실제 구현 위치:
    1. trading_calendar 동기화
    2. instruments / universe members 확인
    3. daily_price_bars 적재
    4. quote_snapshots 적재
    5. position / cash snapshot 적재
    """
    logger.info("daily_sync started | kst=%s", kst_now().isoformat())

    # 1) DB 연결 확인
    test_db_connection()
    logger.info("database connection ok")

    # 2) KIS 연결 확인 (처음엔 monitor mode에서도 토큰 발급까진 확인 가능)
    client = KISClient()
    token = client.issue_access_token()
    logger.info("kis access token issued successfully | token_prefix=%s", token[:8])

    # --- 실제 적재 로직은 다음 단계에서 추가 ---
    logger.info("daily_sync placeholder finished")
    logger.info(
        "current settings | mode=%s trading_enabled=%s kis_env=%s",
        settings.EXECUTION_MODE,
        settings.TRADING_ENABLED,
        settings.KIS_ENV,
    )


if __name__ == "__main__":
    main()
