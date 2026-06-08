"""CLI entry point – Binance Futures Testnet Trading Bot."""

import json
import sys
import os
import time
from typing import Optional

import typer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bot.console import console, show_welcome, show_order_summary, show_order_response, show_success, show_failure, show_error, show_menu, ask_order_details
from bot.validators import ValidationError, validate_symbol, validate_side, validate_order_type, validate_quantity, validate_price, validate_stop_price
from bot.client import BinanceFuturesClient
from bot.orders import OrderManager
from bot.logging_config import setup_logging


def _load_config(config_path: str) -> dict:
    with open(config_path, encoding="utf-8") as f:
        return json.load(f)


def _get_credential(cli_val: str | None, env_var: str, config_val: str | None, label: str) -> str:
    if cli_val:
        return cli_val
    if config_val:
        return config_val
    env = os.environ.get(env_var)
    if env:
        return env
    console.print(f"[red]Error:[/] {label} not provided. Use --{label.lower().replace(' ', '-')}, set {env_var}, or add to config file.")
    raise typer.Exit(1)


def _load_credentials_and_config(api_key, api_secret, config):
    cfg = {}
    config_path = config or "config.json"
    if os.path.isfile(config_path):
        try:
            cfg = _load_config(config_path)
        except Exception as e:
            show_error("Config Error", f"Failed to load config file: {e}")
            raise typer.Exit(1)

    api_key = _get_credential(api_key, "BINANCE_TESTNET_API_KEY", cfg.get("api_key"), "API Key")
    api_secret = _get_credential(api_secret, "BINANCE_TESTNET_API_SECRET", cfg.get("api_secret"), "API Secret")
    return api_key, api_secret, cfg


def _execute_order(api_key, api_secret, symbol, side, order_type, quantity, price, stop_price, logger):
    try:
        symbol = validate_symbol(symbol)
        side = validate_side(side)
        order_type = validate_order_type(order_type)
        quantity_val = validate_quantity(quantity)

        price_val = None
        if order_type in ("LIMIT", "STOP"):
            if not price:
                show_error("Validation Error", "Price is required for LIMIT/STOP orders.")
                raise typer.Exit(1)
            price_val = validate_price(price)

        stop_price_val = None
        if order_type == "STOP":
            if not stop_price:
                show_error("Validation Error", "Stop price is required for STOP orders.")
                raise typer.Exit(1)
            stop_price_val = validate_stop_price(stop_price)
    except ValidationError as e:
        show_error("Validation Error", str(e))
        raise typer.Exit(1)

    show_order_summary(symbol, side, order_type, quantity_val, price_val, stop_price_val)

    client = BinanceFuturesClient(api_key, api_secret, logger)

    with console.status("[bold yellow]Connecting to Binance Futures Testnet...", spinner="dots"):
        try:
            client.ping()
        except Exception:
            show_error(
                "Connection Error",
                "Could not connect to Binance Futures Testnet.",
                "Check your network connection and try again.",
            )
            raise typer.Exit(1)

    manager = OrderManager(client, logger)

    with console.status("[bold yellow]Placing order...", spinner="dots"):
        try:
            response = manager.place_order(symbol, side, order_type, quantity_val, price_val, stop_price_val)
        except PermissionError as e:
            show_error("Authentication Error", str(e), "Verify your API key and secret are correct, and that IP restrictions are disabled.")
            raise typer.Exit(1)
        except ConnectionError as e:
            show_error("Network Error", str(e), "Check your internet connection.")
            raise typer.Exit(1)
        except RuntimeError as e:
            show_error("API Error", str(e), "Check the order parameters and try again.")
            raise typer.Exit(1)
        except Exception as e:
            logger.exception("Unexpected error during order placement")
            show_error("Unexpected Error", str(e))
            raise typer.Exit(1)

    show_order_response(response)

    status = response.get("status", "")
    if status in ("NEW", "FILLED", "PARTIALLY_FILLED"):
        show_success()
    else:
        show_failure(f"Order returned unexpected status: {status}")


app = typer.Typer(
    name="trading-bot",
    help="Binance Futures Testnet Trading Bot – place MARKET, LIMIT, and STOP orders",
    add_completion=False,
    rich_markup_mode="rich",
    pretty_exceptions_show_locals=False,
    no_args_is_help=False,
)


@app.callback(invoke_without_command=True)
def main_callback(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    show_welcome()
    choice = show_menu()

    if choice == "4":
        console.print("[yellow]Goodbye![/]")
        raise typer.Exit()

    logger = setup_logging()
    logger.info("=" * 52)
    logger.info("  TRADING BOT STARTED")
    logger.info("=" * 52)

    api_key, api_secret, cfg = _load_credentials_and_config(None, None, None)

    if choice == "1":
        details = ask_order_details()
        symbol = details["symbol"] or cfg.get("symbol", "")
        side = details["side"] or cfg.get("side", "")
        order_type = details["order_type"] or cfg.get("type", "")
        quantity = details["quantity"] or cfg.get("quantity", "")
        price = details["price"] or cfg.get("price")
        stop_price = details["stop_price"] or cfg.get("stop_price")

        show_welcome()
        _execute_order(api_key, api_secret, symbol, side, order_type, quantity, price, stop_price, logger)

    elif choice == "2":
        console.print("[yellow]Quick mode — use:[/] [bold]python cli.py place-order --help[/]")
        console.print("[yellow]Or run with --config config.json for zero prompts[/]")
        raise typer.Exit()

    elif choice == "3":
        _run_dashboard(api_key, api_secret, logger)


def _run_dashboard(api_key, api_secret, logger):
    client = BinanceFuturesClient(api_key, api_secret, logger)

    try:
        client.ping()
    except Exception:
        show_error("Connection Error", "Could not connect to Binance Futures Testnet.")
        raise typer.Exit(1)

    console.print("[bold green]Dashboard active — refreshing every 5s. Press Ctrl+C to stop.[/]")
    console.print()

    try:
        while True:
            exchange_info = client.get_exchange_info()
            symbols = [s for s in exchange_info.get("symbols", []) if s["symbol"].endswith("USDT")][:5]

            from rich.table import Table
            table = Table(title=f"[bold cyan]Market Snapshot ({time.strftime('%H:%M:%S')})[/]")
            table.add_column("Symbol", style="yellow")
            table.add_column("Status", style="white")
            table.add_column("Base", style="cyan")
            table.add_column("Quote", style="cyan")

            for s in symbols:
                table.add_row(
                    s["symbol"],
                    s["status"],
                    s["baseAsset"],
                    s["quoteAsset"],
                )

            console.clear()
            show_welcome()
            console.print(table)
            console.print()
            console.print("[dim]Press Ctrl+C to exit dashboard[/]")
            time.sleep(5)
    except KeyboardInterrupt:
        console.print("\n[yellow]Dashboard closed.[/]")
        raise typer.Exit()


@app.command()
def place_order(
    api_key: Optional[str] = typer.Option(
        None, "--api-key",
        envvar="BINANCE_TESTNET_API_KEY",
        help="Binance Futures Testnet API key (or set BINANCE_TESTNET_API_KEY env var)",
    ),
    api_secret: Optional[str] = typer.Option(
        None, "--api-secret",
        envvar="BINANCE_TESTNET_API_SECRET",
        help="Binance Futures Testnet API secret (or set BINANCE_TESTNET_API_SECRET env var)",
    ),
    symbol: str = typer.Option(
        ..., "--symbol", prompt=True,
        help="Trading symbol, e.g. BTCUSDT",
    ),
    side: str = typer.Option(
        ..., "--side", prompt=True,
        help="Order side: BUY or SELL",
    ),
    order_type: str = typer.Option(
        ..., "--type", prompt=True,
        help="Order type: MARKET, LIMIT, or STOP",
    ),
    quantity: str = typer.Option(
        ..., "--quantity", prompt=True,
        help="Order quantity in base asset (e.g. 0.001)",
    ),
    price: Optional[str] = typer.Option(
        None, "--price", prompt=True,
        help="Order price in quote asset (required for LIMIT/STOP)",
    ),
    stop_price: Optional[str] = typer.Option(
        None, "--stop-price", prompt=True,
        help="Stop trigger price (required for STOP)",
    ),
    config: Optional[str] = typer.Option(
        None, "--config",
        help="Path to JSON config file with preset values",
    ),
) -> None:
    """Place a MARKET, LIMIT, or STOP order on Binance Futures Testnet."""

    logger = setup_logging()
    logger.info("=" * 52)
    logger.info("  TRADING BOT STARTED")
    logger.info("=" * 52)

    api_key, api_secret, cfg = _load_credentials_and_config(api_key, api_secret, config)

    symbol = symbol or cfg.get("symbol", "")
    side = side or cfg.get("side", "")
    order_type = order_type or cfg.get("type", "")
    quantity = quantity or cfg.get("quantity", "")
    if not price:
        price = cfg.get("price")
    if not stop_price:
        stop_price = cfg.get("stop_price")

    show_welcome()
    _execute_order(api_key, api_secret, symbol, side, order_type, quantity, price, stop_price, logger)


if __name__ == "__main__":
    app()
