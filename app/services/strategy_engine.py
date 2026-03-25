from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass
class TargetPosition:
    """전략 엔진이 최종적으로 산출하는 종목별 목표 상태.

    중요:
    - 목표 '비중'만으로는 주문이 불가능합니다.
    - 실제 주문을 위해서는 목표 '금액'과 목표 '수량'이 필요합니다.
    """

    symbol: str
    sleeve: str  # core | satellite | cash_proxy
    target_weight: float
    target_amount_krw: int
    target_qty: int


class StrategyEngine:
    """전략 계산 엔진 뼈대.

    현재 단계:
    - 실제 지표 계산은 아직 비워둠
    - 목표 수량 계산 방식만 명확히 고정

    추후 구현 위치:
    - 코어/위성 후보 필터
    - 6M, 12-1, 200MA, 20D vol 계산
    - 승인 ETF 풀 로딩
    """

    def __init__(self, cash_buffer_pct: float = 0.01) -> None:
        self.cash_buffer_pct = cash_buffer_pct

    def compute_budget_after_buffer(self, base_budget_krw: int) -> int:
        """체결 오차 / 수수료 / 가격 튐을 감안해 약간의 현금 버퍼를 남깁니다."""
        return int(base_budget_krw * (1 - self.cash_buffer_pct))

    def target_qty_from_amount(self, target_amount_krw: int, reference_price: int) -> int:
        """목표 금액을 기준가격으로 나눠 목표 수량 계산.

        현재 전략의 권장 방식:
        - floor(내림) 사용
        - 주문은 1주 단위 기준
        """
        if reference_price <= 0:
            return 0
        return int(target_amount_krw // reference_price)

    def build_rebalance_preview(self, targets: Iterable[TargetPosition]) -> list[dict]:
        """화면/로그용 주문안 프리뷰 생성.

        나중에 웹 UI에서 반드시 보여줄 4개:
        - 현재 보유수량
        - 목표 보유수량
        - 차이 수량
        - 예상 주문금액

        현재 단계에서는 목표값만 반환합니다.
        """
        return [
            {
                "symbol": t.symbol,
                "sleeve": t.sleeve,
                "target_weight": t.target_weight,
                "target_amount_krw": t.target_amount_krw,
                "target_qty": t.target_qty,
            }
            for t in targets
        ]
