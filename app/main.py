from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from app.config import settings
from app.core.logging_utils import configure_logging
from app.routers.health import router as health_router

# 애플리케이션 시작 시 공통 로깅 설정 적용
configure_logging()

app = FastAPI(
    title="KIS Quant Admin",
    version="0.1.0",
    description="Render + KIS 기반 퀀트 운용 관리자 뼈대",
)

# 라우터 등록
app.include_router(health_router)


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    """최소 관리자 홈 화면.

    현재는 아주 단순한 HTML만 반환합니다.
    나중에 여기서:
    - 오늘 상태
    - 승인 대기 주문
    - 최근 실행 로그
    - 목표 비중표
    등을 보여주게 됩니다.
    """
    return f"""
    <html>
      <head>
        <title>KIS Quant Admin</title>
        <style>
          body {{
            font-family: Arial, sans-serif;
            margin: 40px;
            line-height: 1.6;
          }}
          code {{
            background: #f4f4f4;
            padding: 2px 6px;
            border-radius: 4px;
          }}
        </style>
      </head>
      <body>
        <h1>KIS Quant Admin</h1>
        <p>앱이 정상 구동 중입니다.</p>
        <ul>
          <li>Execution mode: <code>{settings.EXECUTION_MODE}</code></li>
          <li>Trading enabled: <code>{settings.TRADING_ENABLED}</code></li>
          <li>KIS env: <code>{settings.KIS_ENV}</code></li>
        </ul>
        <p>Health check: <a href="/healthz">/healthz</a></p>
      </body>
    </html>
    """
