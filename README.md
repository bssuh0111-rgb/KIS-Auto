# KIS Quant Render Scaffold

Render + Postgres + 한국투자증권(KIS) API용 최소 실행 뼈대입니다.

## 1. Render 설정값

### Web Service
- **Build Command**
  `pip install -r requirements.txt`
- **Start Command**
  `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

### Cron Job 1 - daily sync
- **Command**
  `python -m app.jobs.daily_sync`

### Cron Job 2 - rebalance runner
- **Command**
  `python -m app.jobs.rebalance_runner`

> Root Directory를 비워두면 위 명령은 **repo 루트 기준**으로 실행됩니다.

## 2. 처음 운영 추천 모드
처음에는 반드시 아래처럼 시작하세요.

- `TRADING_ENABLED=false`
- `EXECUTION_MODE=monitor`

즉, 계산/주문안 생성까지만 하고 실제 주문은 하지 않습니다.

## 3. 현재 이 뼈대가 하는 일
- FastAPI `/healthz` 제공
- DB 연결 확인
- 환경변수 로딩
- KIS API 클라이언트 기본 구조 제공
- daily/rebalance cron 파일 제공
- 전략 설정/모드값 읽기

## 4. 다음 단계
이 다음에는 아래 순서로 붙이면 됩니다.

1. 실제 코어 ETF / 위성 승인 ETF 종목코드 입력
2. 일봉 적재 로직 구현
3. signal_metrics 계산 구현
4. order_intents 생성 구현
5. approval_queue 화면 구현
6. KIS 실제 주문 API 호출 연결

## 5. 수정 포인트
- **KIS 기본 URL 변경**: `app/config.py`
- **KIS 요청 헤더 변경**: `app/services/kis_client.py`
- **리밸런싱 계산 로직 추가**: `app/services/strategy_engine.py`
- **웹 화면 라우트 추가**: `app/main.py` 또는 `app/routers/`
- **cron 실제 처리 추가**: `app/jobs/daily_sync.py`, `app/jobs/rebalance_runner.py`
"# KIS-Auto" 
