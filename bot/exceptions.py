class TradingBotError(Exception):
    pass

class BinanceAPIError(TradingBotError):

    def __init__(self, status_code: int, error_code: int, message: str):
        self.status_code = status_code
        self.error_code = error_code
        self.message = message
        super().__init__(f'Binance API Error {error_code}: {message} (HTTP {status_code})')

class ValidationError(TradingBotError):

    def __init__(self, field: str, reason: str):
        self.field = field
        self.reason = reason
        super().__init__(f"Validation error on '{field}': {reason}")

class ConfigurationError(TradingBotError):
    pass

class NetworkError(TradingBotError):
    pass