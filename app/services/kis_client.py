from __future__ import annotations

import logging
from typing import Any, Dict, Optional

import requests

from app.config import settings

logger = logging.getLogger(__name__)


class KISClient:
    """한국투자증권 REST API 최소 클라이언트.

    현재 단계의 목표:
    - 토큰 발급/저장
    - 공통 GET/POST 요청 구조 통일
    - 각 API 엔드포인트 메서드 뼈대 제공

    실제 필드명은 사용자가 업로드한 엑셀 문서를 기준으로 맞췄습니다.
    세부 파라미터는 추후 각 메서드 내부에서 점진적으로 확정합니다.
    """

    def __init__(self) -> None:
        self.base_url = settings.kis_base_url
        self.app_key = settings.KIS_APP_KEY
        self.app_secret = settings.KIS_APP_SECRET
        self.access_token: Optional[str] = None

    # ----------------------------
    # OAuth / auth
    # ----------------------------
    def issue_access_token(self) -> str:
        """접근토큰 발급.

        문서 기준:
        POST /oauth2/tokenP
        body:
          grant_type=client_credentials
          appkey
          appsecret
        """
        url = f"{self.base_url}/oauth2/tokenP"
        payload = {
            "grant_type": "client_credentials",
            "appkey": self.app_key,
            "appsecret": self.app_secret,
        }
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        self.access_token = data.get("access_token")
        if not self.access_token:
            raise RuntimeError(f"KIS token issue failed: {data}")
        return self.access_token

    def revoke_access_token(self) -> dict[str, Any]:
        """토큰 폐기.

        문서 기준:
        POST /oauth2/revokeP
        """
        url = f"{self.base_url}/oauth2/revokeP"
        payload = {
            "appkey": self.app_key,
            "appsecret": self.app_secret,
            "token": self.access_token or "",
        }
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        return response.json()

    def issue_websocket_approval_key(self) -> dict[str, Any]:
        """웹소켓 접속키 발급.

        문서 기준:
        POST /oauth2/Approval
        body:
          grant_type=client_credentials
          appkey
          secretkey
        """
        url = f"{self.base_url}/oauth2/Approval"
        payload = {
            "grant_type": "client_credentials",
            "appkey": self.app_key,
            "secretkey": self.app_secret,
        }
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        return response.json()

    # ----------------------------
    # Common request helpers
    # ----------------------------
    def _auth_headers(self, tr_id: str, tr_cont: str = "") -> Dict[str, str]:
        if not self.access_token:
            self.issue_access_token()

        headers = {
            "content-type": "application/json; charset=utf-8",
            "authorization": f"Bearer {self.access_token}",
            "appkey": self.app_key,
            "appsecret": self.app_secret,
            "tr_id": tr_id,
            "custtype": settings.KIS_CUSTTYPE,
        }
        if tr_cont:
            headers["tr_cont"] = tr_cont
        return headers

    def _get(
        self,
        path: str,
        tr_id: str,
        params: Optional[Dict[str, Any]] = None,
        tr_cont: str = "",
    ) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        headers = self._auth_headers(tr_id=tr_id, tr_cont=tr_cont)
        response = requests.get(url, headers=headers, params=params, timeout=30)
        response.raise_for_status()
        return response.json()

    def _post(
        self,
        path: str,
        tr_id: str,
        body: Optional[Dict[str, Any]] = None,
    ) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        headers = self._auth_headers(tr_id=tr_id)
        response = requests.post(url, headers=headers, json=body or {}, timeout=30)
        response.raise_for_status()
        return response.json()

    # ----------------------------
    # Quote / market data APIs
    # ----------------------------
    def get_holiday(self, base_date: str) -> dict[str, Any]:
        """국내휴장일조회.

        엑셀 기준:
        GET /uapi/domestic-stock/v1/quotations/chk-holiday
        TR_ID:
          live = CTCA0903R
        """
        return self._get(
            path="/uapi/domestic-stock/v1/quotations/chk-holiday",
            tr_id="CTCA0903R",
            params={"BASS_DT": base_date, "CTX_AREA_NK": "", "CTX_AREA_FK": ""},
        )

    def get_daily_itemchart_price(
        self,
        symbol: str,
        period_code: str = "D",
        adjusted_price: str = "1",
    ) -> dict[str, Any]:
        """국내주식기간별시세(일/주/월/년).

        문서 메모:
        - endpoint: /uapi/domestic-stock/v1/quotations/inquire-daily-itemchartprice
        - live/paper TR_ID: FHKST03010100
        - 건수 제한(문서 기준 최대 100건) 때문에 앱에서는 일봉 누적 저장 구조를 권장합니다.
        """
        return self._get(
            path="/uapi/domestic-stock/v1/quotations/inquire-daily-itemchartprice",
            tr_id="FHKST03010100",
            params={
                "FID_COND_MRKT_DIV_CODE": "J",
                "FID_INPUT_ISCD": symbol,
                "FID_PERIOD_DIV_CODE": period_code,
                "FID_ORG_ADJ_PRC": adjusted_price,
            },
        )

    def get_stock_quote(self, symbol: str) -> dict[str, Any]:
        """주식현재가 시세."""
        return self._get(
            path="/uapi/domestic-stock/v1/quotations/inquire-price",
            tr_id="FHKST01010100",
            params={
                "FID_COND_MRKT_DIV_CODE": "J",
                "FID_INPUT_ISCD": symbol,
            },
        )

    def get_etf_quote(self, symbol: str) -> dict[str, Any]:
        """ETF/ETN 현재가.

        주의:
        문서상 모의투자 미지원.
        따라서 paper 환경에서는 실패할 수 있으므로, 코드에서 fallback 처리 필요.
        """
        return self._get(
            path="/uapi/etfetn/v1/quotations/inquire-price",
            tr_id="FHPST02400000",
            params={
                "FID_COND_MRKT_DIV_CODE": "J",
                "FID_INPUT_ISCD": symbol,
            },
        )

    def get_product_info(self, symbol: str) -> dict[str, Any]:
        """상품기본조회.

        실제 구현 시 symbol 메타데이터 적재용으로 사용합니다.
        """
        return self._get(
            path="/uapi/domestic-stock/v1/quotations/search-info",
            tr_id="CTPF1604R",
            params={
                "PDNO": symbol,
                "PRDT_TYPE_CD": "300",
            },
        )

    # ----------------------------
    # Account / balance APIs
    # ----------------------------
    def get_balance(self, ctx_area_fk100: str = "", ctx_area_nk100: str = "") -> dict[str, Any]:
        """주식잔고조회.

        문서상 연속조회 키:
        - CTX_AREA_FK100
        - CTX_AREA_NK100
        """
        tr_id = "VTTC8434R" if settings.KIS_ENV == "paper" else "TTTC8434R"
        return self._get(
            path="/uapi/domestic-stock/v1/trading/inquire-balance",
            tr_id=tr_id,
            params={
                "CANO": settings.KIS_ACCOUNT_NO,
                "ACNT_PRDT_CD": settings.KIS_ACCOUNT_PRODUCT_CODE,
                "AFHR_FLPR_YN": "N",
                "OFL_YN": "",
                "INQR_DVSN": "02",
                "UNPR_DVSN": "01",
                "FUND_STTL_ICLD_YN": "N",
                "FNCG_AMT_AUTO_RDPT_YN": "N",
                "PRCS_DVSN": "00",
                "CTX_AREA_FK100": ctx_area_fk100,
                "CTX_AREA_NK100": ctx_area_nk100,
            },
        )

    def get_sellable_quantity(self, symbol: str, price: str = "0") -> dict[str, Any]:
        """매도가능수량조회."""
        tr_id = "VTTC8908R" if settings.KIS_ENV == "paper" else "TTTC8908R"
        return self._get(
            path="/uapi/domestic-stock/v1/trading/inquire-psbl-rvsecncl",
            tr_id=tr_id,
            params={
                "CANO": settings.KIS_ACCOUNT_NO,
                "ACNT_PRDT_CD": settings.KIS_ACCOUNT_PRODUCT_CODE,
                "PDNO": symbol,
                "ORD_UNPR": price,
                "ORD_DVSN": settings.DEFAULT_ORDER_TYPE,
                "CMA_EVLU_AMT_ICLD_YN": "N",
                "OVRS_ICLD_YN": "N",
            },
        )

    def get_order_fills(
        self,
        start_date: str,
        end_date: str,
        symbol: str = "",
        ctx_area_fk100: str = "",
        ctx_area_nk100: str = "",
    ) -> dict[str, Any]:
        """주식일별주문체결조회."""
        tr_id = "VTTC8001R" if settings.KIS_ENV == "paper" else "TTTC8001R"
        return self._get(
            path="/uapi/domestic-stock/v1/trading/inquire-daily-ccld",
            tr_id=tr_id,
            params={
                "CANO": settings.KIS_ACCOUNT_NO,
                "ACNT_PRDT_CD": settings.KIS_ACCOUNT_PRODUCT_CODE,
                "INQR_STRT_DT": start_date,
                "INQR_END_DT": end_date,
                "SLL_BUY_DVSN_CD": "00",
                "INQR_DVSN": "00",
                "PDNO": symbol,
                "CCLD_DVSN": "00",
                "ORD_GNO_BRNO": "",
                "ODNO": "",
                "INQR_DVSN_3": "00",
                "INQR_DVSN_1": "",
                "CTX_AREA_FK100": ctx_area_fk100,
                "CTX_AREA_NK100": ctx_area_nk100,
            },
        )

    def get_account_asset_balance(self) -> dict[str, Any]:
        """투자계좌자산현황조회.

        문서상 모의투자 미지원.
        """
        return self._get(
            path="/uapi/domestic-stock/v1/trading/inquire-account-balance",
            tr_id="CTRP6548R",
            params={
                "CANO": settings.KIS_ACCOUNT_NO,
                "ACNT_PRDT_CD": settings.KIS_ACCOUNT_PRODUCT_CODE,
                "INQR_DVSN_1": "",
                "BSPR_BF_DT_APLY_YN": "",
            },
        )

    # ----------------------------
    # Order APIs
    # ----------------------------
    def build_order_hashkey(self, body: Dict[str, Any]) -> dict[str, Any]:
        """Hashkey 발급.

        주문 POST 전에 필요할 수 있으므로 별도 메서드로 분리합니다.
        """
        url = f"{self.base_url}/uapi/hashkey"
        headers = {
            "content-type": "application/json; charset=utf-8",
            "appkey": self.app_key,
            "appsecret": self.app_secret,
        }
        response = requests.post(url, headers=headers, json=body, timeout=30)
        response.raise_for_status()
        return response.json()

    def place_cash_order(
        self,
        symbol: str,
        side: str,
        qty: int,
        price: str,
        order_type: str | None = None,
    ) -> dict[str, Any]:
        """주식주문(현금).

        중요:
        - 문서 예시 기준 BODY 키는 대문자 사용
        - ORD_QTY, ORD_UNPR도 문자열로 보내는 편이 안전
        - side에 따라 TR_ID가 달라집니다.

        side:
        - buy
        - sell
        """
        if side not in {"buy", "sell"}:
            raise ValueError("side must be 'buy' or 'sell'")

        if settings.KIS_ENV == "paper":
            tr_id = "VTTC0012U" if side == "buy" else "VTTC0011U"
        else:
            tr_id = "TTTC0012U" if side == "buy" else "TTTC0011U"

        body = {
            "CANO": settings.KIS_ACCOUNT_NO,
            "ACNT_PRDT_CD": settings.KIS_ACCOUNT_PRODUCT_CODE,
            "PDNO": symbol,
            "ORD_DVSN": order_type or settings.DEFAULT_ORDER_TYPE,
            "ORD_QTY": str(qty),
            "ORD_UNPR": str(price),
        }

        hashkey_data = self.build_order_hashkey(body)
        hashkey = hashkey_data.get("HASH")

        url = f"{self.base_url}/uapi/domestic-stock/v1/trading/order-cash"
        headers = self._auth_headers(tr_id=tr_id)
        if hashkey:
            headers["hashkey"] = hashkey

        response = requests.post(url, headers=headers, json=body, timeout=30)
        response.raise_for_status()
        return response.json()

    def modify_or_cancel_order(self, original_order_no: str, qty: int, price: str, mode: str) -> dict[str, Any]:
        """주식주문(정정취소) placeholder.

        추후 정확한 요청 BODY는 업로드된 엑셀 문서 기준으로 세부 구현합니다.
        """
        path = "/uapi/domestic-stock/v1/trading/order-rvsecncl"
        tr_id = "VTTC0803U" if settings.KIS_ENV == "paper" else "TTTC0803U"
        body = {
            "CANO": settings.KIS_ACCOUNT_NO,
            "ACNT_PRDT_CD": settings.KIS_ACCOUNT_PRODUCT_CODE,
            "KRX_FWDG_ORD_ORGNO": "",
            "ORGN_ODNO": original_order_no,
            "ORD_DVSN": settings.DEFAULT_ORDER_TYPE,
            "RVSE_CNCL_DVSN_CD": mode,
            "ORD_QTY": str(qty),
            "ORD_UNPR": str(price),
            "QTY_ALL_ORD_YN": "N",
        }
        return self._post(path=path, tr_id=tr_id, body=body)
