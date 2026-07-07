import logging
from bot.client import BinanceClient
from bot.validators import validate_order_params
logger = logging.getLogger(__name__)

class OrderManager:

    def __init__(self, client: BinanceClient):
        self._client = client

    def _build_api_params(self, validated: dict) -> dict:
        params = {'symbol': validated['symbol'], 'side': validated['side'], 'type': validated['order_type'], 'quantity': str(validated['quantity'])}
        if validated['price'] is not None:
            params['price'] = str(validated['price'])
            params['timeInForce'] = 'GTC'
        if validated['stop_price'] is not None:
            params['stopPrice'] = str(validated['stop_price'])
        return params

    def _parse_response(self, response: dict) -> dict:
        return {'orderId': response.get('orderId'), 'symbol': response.get('symbol'), 'side': response.get('side'), 'type': response.get('type'), 'status': response.get('status'), 'origQty': response.get('origQty'), 'executedQty': response.get('executedQty'), 'avgPrice': response.get('avgPrice'), 'price': response.get('price'), 'stopPrice': response.get('stopPrice'), 'timeInForce': response.get('timeInForce'), 'updateTime': response.get('updateTime')}

    def place_order(self, symbol: str, side: str, order_type: str, quantity: float, price: float | None=None, stop_price: float | None=None) -> dict:
        validated = validate_order_params(symbol=symbol, side=side, order_type=order_type, quantity=quantity, price=price, stop_price=stop_price)
        logger.info('Submitting %s %s order: %s %s @ %s', validated['order_type'], validated['side'], validated['quantity'], validated['symbol'], validated['price'] or 'MARKET')
        api_params = self._build_api_params(validated)
        response = self._client.place_order(**api_params)
        parsed = self._parse_response(response)
        logger.info('Order result: orderId=%s, status=%s, executedQty=%s', parsed['orderId'], parsed['status'], parsed['executedQty'])
        return parsed