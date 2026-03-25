from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    """애플리케이션 전체 설정.

    중요:
    - 실제 민감정보(app key / secret)는 절대 코드에 하드코딩하지 않습니다.
    - Render 환경변수 또는 로컬 .env 파일에서만 주입합니다.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # ----- app -----
    APP_ENV: str = Field(default="production")
    APP_TIMEZONE: str = Field(default="Asia/Seoul")
    LOG_LEVEL: str = Field(default="INFO")

    # ----- database -----
    DATABASE_URL: str = Field(default="")

    # ----- KIS -----
    KIS_ENV: str = Field(default="paper")  # paper | live
    KIS_APP_KEY: str = Field(default="")
    KIS_APP_SECRET: str = Field(default="")
    KIS_ACCOUNT_NO: str = Field(default="")
    KIS_ACCOUNT_PRODUCT_CODE: str = Field(default="01")
    KIS_CUSTTYPE: str = Field(default="P")

    # ----- execution -----
    TRADING_ENABLED: bool = Field(default=False)
    EXECUTION_MODE: str = Field(default="monitor")  # monitor | semi_auto | full_auto

    # ----- portfolio budget -----
    BUDGET_MODE: str = Field(default="fixed")  # fixed | equity_based
    FIXED_BUDGET_KRW: int = Field(default=10_000_000)
    CASH_BUFFER_PCT: float = Field(default=0.01)

    # ----- strategy weights -----
    CORE_WEIGHT: float = Field(default=0.85)
    SATELLITE_WEIGHT: float = Field(default=0.15)

    # ----- rebalance thresholds -----
    MIN_ORDER_AMOUNT_KRW: int = Field(default=20_000)
    MIN_REBALANCE_DIFF_PCT: float = Field(default=0.005)

    # ----- order defaults -----
    DEFAULT_ORDER_TYPE: str = Field(default="00")

    # ----- optional admin auth -----
    ADMIN_USERNAME: str = Field(default="")
    ADMIN_PASSWORD: str = Field(default="")

    @property
    def kis_base_url(self) -> str:
        """KIS REST 기본 도메인.

        엑셀 문서 기준:
        - 실전: https://openapi.koreainvestment.com:9443
        - 모의: https://openapivts.koreainvestment.com:29443
        """
        if self.KIS_ENV == "live":
            return "https://openapi.koreainvestment.com:9443"
        return "https://openapivts.koreainvestment.com:29443"


settings = Settings()
