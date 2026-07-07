import hashlib
import hmac
import logging
import time
from urllib.parse import urlencode
import requests
from bot.exceptions import BinanceAPIError, NetworkError
logger = logging.getLogger(__name__)
BASE_URL = 'https://testnet.binancefuture.com'
REQUEST_TIMEOUT = 10
RECV_WINDOW = 5000

class BinanceClient:

    def __init__(self, api_key: str, api_secret: str):
        self._api_key = api_key
        self._api_secret = api_secret
        self._session = requests.Session()
        self._session.headers.update({'X-MBX-APIKEY': self._api_key, 'Content-Type': 'application/x-www-form-urlencoded'})
        logger.debug('BinanceClient initialized (base_url=%s)', BASE_URL)

    def _get_timestamp(self) -> int:
        return int(time.time() * 1000)

    def _sign_params(self, params: dict) -> dict:
        params['timestamp'] = self._get_timestamp()
        params['recvWindow'] = RECV_WINDOW
        query_string = urlencode(params)
        signature = hmac.new(self._api_secret.encode('utf-8'), query_string.encode('utf-8'), hashlib.sha256).hexdigest()
        params['signature'] = signature
        return params

    def _request(self, method: str, endpoint: str, params: dict | None=None, signed: bool=False) -> dict:
        url = f'{BASE_URL}{endpoint}'
        params = params or {}
        if signed:
            params = self._sign_params(params)
        safe_params = {k: v for k, v in params.items() if k != 'signature'}
        logger.debug('API Request: %s %s | params=%s', method, endpoint, safe_params)
        try:
            response = self._session.request(method=method, url=url, params=params if method == 'GET' else None, data=params if method == 'POST' else None, timeout=REQUEST_TIMEOUT)
        except requests.exceptions.Timeout:
            logger.error('Request timeout: %s %s (timeout=%ds)', method, endpoint, REQUEST_TIMEOUT)
            raise NetworkError(f'Request timed out after {REQUEST_TIMEOUT}s. Please check your network connection and try again.')
        except requests.exceptions.ConnectionError as e:
            logger.error('Connection error: %s %s | %s', method, endpoint, e)
            raise NetworkError('Could not connect to Binance Testnet. Please check your internet connection and try again.')
        except requests.exceptions.RequestException as e:
            logger.error('Request failed: %s %s | %s', method, endpoint, e)
            raise NetworkError(f'Request failed: {e}')
        logger.debug('API Response: %s %s | status=%d | body=%s', method, endpoint, response.status_code, response.text)
        try:
            data = response.json()
        except ValueError:
            logger.error('Invalid JSON response: %s', response.text)
            raise BinanceAPIError(status_code=response.status_code, error_code=-1, message=f'Invalid JSON response from API: {response.text[:200]}')
        if 'code' in data and 'msg' in data and (data['code'] < 0):
            logger.error("Binance API error: code=%d, msg='%s', status=%d", data['code'], data['msg'], response.status_code)
            raise BinanceAPIError(status_code=response.status_code, error_code=data['code'], message=data['msg'])
        if response.status_code >= 400:
            logger.error('HTTP error: status=%d, body=%s', response.status_code, response.text)
            raise BinanceAPIError(status_code=response.status_code, error_code=data.get('code', -1), message=data.get('msg', f'HTTP {response.status_code}'))
        return data

    def ping(self) -> bool:
        self._request('GET', '/fapi/v1/ping')
        logger.info('Ping successful — Binance Testnet is reachable')
        return True

    def get_server_time(self) -> int:
        data = self._request('GET', '/fapi/v1/time')
        return data['serverTime']

    def get_exchange_info(self) -> dict:
        return self._request('GET', '/fapi/v1/exchangeInfo')

    def place_order(self, **params) -> dict:
        logger.info('Placing order: symbol=%s, side=%s, type=%s, quantity=%s', params.get('symbol'), params.get('side'), params.get('type'), params.get('quantity'))
        response = self._request('POST', '/fapi/v1/order', params=params, signed=True)
        logger.info('Order placed successfully: orderId=%s, status=%s', response.get('orderId'), response.get('status'))
        return response