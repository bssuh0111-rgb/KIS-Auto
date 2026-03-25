from __future__ import annotations

import logging

from app.config import settings
from app.core.logging_utils import configure_logging
from app.core.time_utils import kst_now
from app.db import test_db_connection
from app.services.strategy_engine import StrategyEngine, TargetPosition

configure_logging()
logger = logging.getLogger(__name__)


def main() -> None:
    """리밸런싱 실행 잡.

    현재 단계:
    - DB 연결 확인
    - 설정값 기준 예산 계산 예시
    - monitor / semi_auto / full_auto 분기 구조만 고정

    추후 실제 구현 위치:
    1. 오늘이 마지막 개장일/주문일인지 판정
    2. signal_runs / signal_metrics 계산
    3. target_allocations 생성
    4. order_intents 생성
    5. approval_queue 또는 broker_orders로 분기
    """
    logger.info("rebalance_runner started | kst=%s", kst_now().isoformat())

    # 1) DB 연결 확인
    test_db_connection()
    logger.info("database connection ok")

    # 2) 예산 계산 예시
    engine = StrategyEngine(cash_buffer_pct=settings.CASH_BUFFER_PCT)
    effective_budget = engine.compute_budget_after_buffer(settings.FIXED_BUDGET_KRW)

    logger.info(
        "effective budget calculated | fixed_budget=%s effective_budget=%s",
        settings.FIXED_BUDGET_KRW,
        effective_budget,
    )

    # 3) 목표 수량 계산 예시 (실제 전략값 아님)
    # 아래는 단순 샘플입니다. 나중에 실제 목표 비중 계산값으로 교체합니다.
    sample_price = 10_000
    sample_amount = int(effective_budget * 0.10)
    sample_qty = engine.target_qty_from_amount(sample_amount, sample_price)

    sample_target = TargetPosition(
        symbol="000000",
        sleeve="core",
        target_weight=0.10,
        target_amount_krw=sample_amount,
        target_qty=sample_qty,
    )

    preview = engine.build_rebalance_preview([sample_target])
    logger.info("sample rebalance preview=%s", preview)

    # 4) 실행 정책 분기
    if settings.EXECUTION_MODE == "monitor":
        logger.info("monitor mode: calculate only, do not create executable orders")
    elif settings.EXECUTION_MODE == "semi_auto":
        logger.info("semi_auto mode: create approval queue items")
    elif settings.EXECUTION_MODE == "full_auto":
        if settings.TRADING_ENABLED:
            logger.info("full_auto mode with trading enabled: eligible for broker order execution")
        else:
            logger.warning("full_auto selected but TRADING_ENABLED=false, skipping live order execution")
    else:
        raise ValueError(f"Unknown EXECUTION_MODE: {settings.EXECUTION_MODE}")

    logger.info("rebalance_runner placeholder finished")


if __name__ == "__main__":
    main()
