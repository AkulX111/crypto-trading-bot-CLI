"""
Binance Futures Testnet API client wrapper.
Handles authentication, request signing, and HTTP communication.
"""

import hashlib
import hmac
import time
from typing import Any, Optional
from urllib.parse import urlencode

import requests

from bot.logging_config import setup_logger

logger = setup_logger("client")

TESTNET_BASE_URL = "https://testnet.binancefuture.com"
API_VERSION = "/fapi/v1"
DEFAULT_RECV_WINDOW = 5000


class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error [{code}]: {message}")


class BinanceClient:
    """
    Lightweight wrapper around Binance Futures Testnet REST API.

    Handles:
    - HMAC-SHA256 request signing
    - Timestamp generation
    - GET and POST requests with proper headers
    - Error parsing and raising BinanceAPIError
    """

    def __init__(self, api_key: str, api_secret: str, recv_window: int = DEFAULT_RECV_WINDOW):
        """
        Initialize the Binance client.

        Args:
            api_key: Your Binance Testnet API key
            api_secret: Your Binance Testnet API secret
            recv_window: Time window (ms) for request validity (default 5000)
        """
        if not api_key or not api_secret:
            raise ValueError("API key and secret must not be empty.")

        self.api_key = api_key
        self.api_secret = api_secret
        self.recv_window = recv_window
        self.base_url = TESTNET_BASE_URL
        self.session = requests.Session()
        self.session.headers.update(
            {
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )
        logger.info(f"BinanceClient initialized — endpoint: {self.base_url}")

    def _timestamp(self) -> int:
        """Return current UTC time in milliseconds."""
        return int(time.time() * 1000)

    def _sign(self, params: dict) -> str:
        """
        Generate HMAC-SHA256 signature for request parameters.

        Args:
            params: Query parameters to sign

        Returns:
            Hex digest signature string
        """
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _build_signed_params(self, params: Optional[dict] = None) -> dict:
        """
        Add timestamp, recvWindow, and signature to params.

        Args:
            params: Base request parameters

        Returns:
            Parameters dict with timestamp and signature added
        """
        params = params or {}
        params["timestamp"] = self._timestamp()
        params["recvWindow"] = self.recv_window
        params["signature"] = self._sign(params)
        return params

    def _handle_response(self, response: requests.Response) -> dict:
        """
        Parse and validate the HTTP response from Binance.

        Args:
            response: requests.Response object

        Returns:
            Parsed JSON response dict

        Raises:
            BinanceAPIError: If Binance returns an error payload
            requests.HTTPError: If response status is non-2xx
        """
        logger.debug(f"Response status: {response.status_code}")
        logger.debug(f"Response body: {response.text[:500]}")  # truncate for log safety

        try:
            data = response.json()
        except ValueError:
            logger.error("Failed to parse response as JSON.")
            response.raise_for_status()
            return {}

        # Binance API errors have a 'code' field (negative integers) and 'msg'
        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            logger.error(f"Binance API error: code={data['code']}, msg={data.get('msg')}")
            raise BinanceAPIError(code=data["code"], message=data.get("msg", "Unknown error"))

        return data

    def get(self, endpoint: str, params: Optional[dict] = None) -> dict:
        """
        Send a signed GET request.

        Args:
            endpoint: API endpoint path (e.g., '/fapi/v1/order')
            params: Optional query parameters

        Returns:
            Parsed JSON response

        Raises:
            BinanceAPIError: On API-level errors
            requests.ConnectionError / Timeout: On network errors
        """
        signed_params = self._build_signed_params(params)
        url = f"{self.base_url}{endpoint}"

        logger.info(f"GET {url} | params: {self._safe_params(signed_params)}")

        try:
            response = self.session.get(url, params=signed_params, timeout=10)
        except requests.exceptions.ConnectionError as exc:
            logger.error(f"Network connection error on GET {url}: {exc}")
            raise
        except requests.exceptions.Timeout as exc:
            logger.error(f"Request timed out on GET {url}: {exc}")
            raise

        return self._handle_response(response)

    def post(self, endpoint: str, params: Optional[dict] = None) -> dict:
        """
        Send a signed POST request.

        Args:
            endpoint: API endpoint path (e.g., '/fapi/v1/order')
            params: Request body parameters

        Returns:
            Parsed JSON response

        Raises:
            BinanceAPIError: On API-level errors
            requests.ConnectionError / Timeout: On network errors
        """
        signed_params = self._build_signed_params(params)
        url = f"{self.base_url}{endpoint}"

        logger.info(f"POST {url} | params: {self._safe_params(signed_params)}")

        try:
            response = self.session.post(url, data=signed_params, timeout=10)
        except requests.exceptions.ConnectionError as exc:
            logger.error(f"Network connection error on POST {url}: {exc}")
            raise
        except requests.exceptions.Timeout as exc:
            logger.error(f"Request timed out on POST {url}: {exc}")
            raise

        return self._handle_response(response)

    @staticmethod
    def _safe_params(params: dict) -> dict:
        """Return params dict with signature hidden for safe logging."""
        safe = dict(params)
        if "signature" in safe:
            safe["signature"] = "***"
        return safe

    def get_exchange_info(self) -> dict:
        """Fetch exchange info to validate symbols (no auth required)."""
        url = f"{self.base_url}/fapi/v1/exchangeInfo"
        logger.info(f"GET {url} (no auth)")
        try:
            response = self.session.get(url, timeout=10)
            return self._handle_response(response)
        except requests.exceptions.RequestException as exc:
            logger.error(f"Failed to fetch exchange info: {exc}")
            raise

    def get_account(self) -> dict:
        """Fetch account information (balance, positions)."""
        return self.get("/fapi/v2/account")

    def validate_symbol_exists(self, symbol: str) -> bool:
        """
        Check if a symbol is listed on Binance Futures Testnet.

        Args:
            symbol: Trading pair to check (e.g., BTCUSDT)

        Returns:
            True if symbol exists, False otherwise
        """
        try:
            info = self.get_exchange_info()
            symbols = [s["symbol"] for s in info.get("symbols", [])]
            exists = symbol in symbols
            if not exists:
                logger.warning(f"Symbol '{symbol}' not found on Binance Futures Testnet.")
            return exists
        except Exception as exc:
            logger.error(f"Could not validate symbol: {exc}")
            # Return True to avoid blocking if exchange info is unavailable
            return True
