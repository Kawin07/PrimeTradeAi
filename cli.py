import io
import os
import sys
import click
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from bot.client import BinanceClient
from bot.exceptions import BinanceAPIError, ConfigurationError, NetworkError, TradingBotError, ValidationError
from bot.logging_config import setup_logging
from bot.orders import OrderManager
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
console = Console()

def _load_credentials() -> tuple[str, str]:
    load_dotenv()
    api_key = os.getenv('BINANCE_TESTNET_API_KEY', '').strip()
    api_secret = os.getenv('BINANCE_TESTNET_API_SECRET', '').strip()
    if not api_key or api_key == 'your_api_key_here':
        raise ConfigurationError('BINANCE_TESTNET_API_KEY is not set. Copy .env.example to .env and add your Binance Testnet API key.')
    if not api_secret or api_secret == 'your_api_secret_here':
        raise ConfigurationError('BINANCE_TESTNET_API_SECRET is not set. Copy .env.example to .env and add your Binance Testnet API secret.')
    return (api_key, api_secret)

def _create_client() -> BinanceClient:
    api_key, api_secret = _load_credentials()
    return BinanceClient(api_key=api_key, api_secret=api_secret)

def _display_order_request(symbol: str, side: str, order_type: str, quantity: float, price: float | None, stop_price: float | None) -> None:
    lines = [f'[bold]Symbol:[/bold]      {symbol.upper()}', f'[bold]Side:[/bold]        {side.upper()}', f'[bold]Type:[/bold]        {order_type.upper()}', f'[bold]Quantity:[/bold]    {quantity}']
    if price is not None:
        lines.append(f'[bold]Price:[/bold]       {price}')
    if stop_price is not None:
        lines.append(f'[bold]Stop Price:[/bold]  {stop_price}')
    content = '\n'.join(lines)
    panel = Panel(content, title='[bold cyan]Order Request[/bold cyan]', border_style='cyan', padding=(1, 2))
    console.print(panel)

def _display_order_response(response: dict) -> None:
    table = Table(title='Order Response', show_header=True, header_style='bold magenta', border_style='bright_blue', padding=(0, 1))
    table.add_column('Field', style='bold', min_width=14)
    table.add_column('Value', min_width=20)
    field_map = [('orderId', 'Order ID'), ('symbol', 'Symbol'), ('side', 'Side'), ('type', 'Type'), ('status', 'Status'), ('origQty', 'Original Qty'), ('executedQty', 'Executed Qty'), ('avgPrice', 'Avg Price'), ('price', 'Price'), ('stopPrice', 'Stop Price'), ('timeInForce', 'Time In Force')]
    for key, label in field_map:
        value = response.get(key)
        if value is not None and str(value) != '0' and (str(value) != ''):
            if key == 'status':
                if value == 'FILLED':
                    value_text = f'[bold green]{value}[/bold green]'
                elif value == 'NEW':
                    value_text = f'[bold yellow]{value}[/bold yellow]'
                elif value in ('CANCELED', 'REJECTED', 'EXPIRED'):
                    value_text = f'[bold red]{value}[/bold red]'
                else:
                    value_text = str(value)
            elif key == 'side':
                color = 'green' if value == 'BUY' else 'red'
                value_text = f'[bold {color}]{value}[/bold {color}]'
            else:
                value_text = str(value)
            table.add_row(label, value_text)
    console.print()
    console.print(table)

def _display_success(order_type: str, side: str, quantity: float, symbol: str) -> None:
    console.print()
    console.print(f'[bold green][OK] Order placed successfully![/bold green]  ({order_type} {side} {quantity} {symbol})')
    console.print()

def _display_error(error: Exception) -> None:
    console.print()
    if isinstance(error, ValidationError):
        console.print(f'[bold red][FAIL] Validation Error[/bold red]: {error.reason}\n   Field: [bold]{error.field}[/bold]')
    elif isinstance(error, BinanceAPIError):
        console.print(f'[bold red][FAIL] Binance API Error[/bold red] [{error.error_code}]: {error.message}\n   HTTP Status: {error.status_code}')
    elif isinstance(error, ConfigurationError):
        console.print(f'[bold red][FAIL] Configuration Error[/bold red]: {error}\n   [dim]Hint: Copy .env.example to .env and fill in your API credentials.[/dim]')
    elif isinstance(error, NetworkError):
        console.print(f'[bold red][FAIL] Network Error[/bold red]: {error}\n   [dim]Hint: Check your internet connection and try again.[/dim]')
    elif isinstance(error, TradingBotError):
        console.print(f'[bold red][FAIL] Error[/bold red]: {error}')
    else:
        console.print(f'[bold red][FAIL] Unexpected Error[/bold red]: {error}\n   [dim]Check logs/trading_bot.log for full details.[/dim]')
    console.print()

@click.group()
@click.option('--debug', is_flag=True, help='Enable debug-level console logging.')
def cli(debug: bool) -> None:
    log_level = 'DEBUG' if debug else 'WARNING'
    setup_logging(log_level=log_level)

@cli.command()
@click.option('--symbol', '-s', required=True, help='Trading pair (e.g., BTCUSDT).')
@click.option('--side', '-S', required=True, type=click.Choice(['BUY', 'SELL'], case_sensitive=False), help='Order side.')
@click.option('--type', '-t', 'order_type', required=True, type=click.Choice(['MARKET', 'LIMIT', 'STOP_MARKET'], case_sensitive=False), help='Order type.')
@click.option('--quantity', '-q', required=True, type=float, help='Order quantity.')
@click.option('--price', '-p', type=float, default=None, help='Limit price (required for LIMIT orders).')
@click.option('--stop-price', type=float, default=None, help='Stop/trigger price (required for STOP_MARKET orders).')
def order(symbol: str, side: str, order_type: str, quantity: float, price: float | None, stop_price: float | None) -> None:
    try:
        from bot.validators import validate_order_params
        validate_order_params(symbol=symbol, side=side, order_type=order_type, quantity=quantity, price=price, stop_price=stop_price)
        _display_order_request(symbol, side, order_type, quantity, price, stop_price)
        client = _create_client()
        manager = OrderManager(client)
        response = manager.place_order(symbol=symbol, side=side, order_type=order_type, quantity=quantity, price=price, stop_price=stop_price)
        _display_order_response(response)
        _display_success(order_type.upper(), side.upper(), quantity, symbol.upper())
    except (TradingBotError, Exception) as e:
        _display_error(e)
        sys.exit(1)

@cli.command()
def ping() -> None:
    try:
        client = _create_client()
        client.ping()
        server_time = client.get_server_time()
        console.print()
        console.print('[bold green][OK] Connection successful![/bold green]')
        console.print(f'   Server time: [cyan]{server_time}[/cyan]')
        console.print()
    except (TradingBotError, Exception) as e:
        _display_error(e)
        sys.exit(1)
if __name__ == '__main__':
    cli()