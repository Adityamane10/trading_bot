"""Low-level Binance Futures Testnet REST API client."""

import hashlib
import hmac
import time
import urllib.parse

import requests

BASE_URL = "https://testnet.binancefuture.com"


class BinanceFuturesClient:
    def __init__(self, api_key: str, api_secret: str, logger):
        self.api_key = api_key
        self.api_secret = api_secret
        self.logger = logger
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })

    def _sign(self, params: dict) -> str:
        query_string = urllib.parse.urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _request(self, method: str, endpoint: str, signed: bool = False, params: dict | None = None):
        url = f"{BASE_URL}{endpoint}"
        req_params = params.copy() if params else {}

        if signed:
            req_params["timestamp"] = int(time.time() * 1000)
            req_params["signature"] = self._sign(req_params)

        self.logger.info(f"REQUEST  {method} {endpoint} params={req_params}")

        try:
            resp = self.session.request(method, url, params=req_params)
        except requests.exceptions.ConnectionError:
            self.logger.error("Network error: unable to reach Binance Futures Testnet.")
            raise ConnectionError("Could not connect to Binance Futures Testnet. Check your network.")

        self.logger.info(f"RESPONSE {method} {endpoint} status={resp.status_code} body={resp.text[:2000]}")

        if resp.status_code == 401:
            raise PermissionError("Invalid API key or secret. Check your credentials.")
        if resp.status_code == 429:
            self.logger.warning("Rate limit hit. Consider slowing down requests.")

        try:
            resp.raise_for_status()
        except requests.exceptions.HTTPError:
            try:
                err = resp.json()
                msg = err.get("msg", resp.text)
            except Exception:
                msg = resp.text
            self.logger.error(f"API error: {msg}")
            raise RuntimeError(f"Binance API error: {msg}")

        return resp.json()

    def ping(self) -> dict:
        return self._request("GET", "/fapi/v1/ping")

    def get_exchange_info(self) -> dict:
        return self._request("GET", "/fapi/v1/exchangeInfo")

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float | None = None,
        stop_price: float | None = None,
    ) -> dict:
        params: dict = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": str(quantity),
        }
        if order_type == "LIMIT":
            params["price"] = str(price)
            params["timeInForce"] = "GTC"
        elif order_type == "STOP":
            params["stopPrice"] = str(stop_price)
            params["price"] = str(price)
            params["timeInForce"] = "GTC"

        return self._request("POST", "/fapi/v1/order", signed=True, params=params)
