"""Rich terminal UI helpers."""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.align import Align
from rich.prompt import Prompt

console = Console()


def show_welcome() -> None:
    panel = Panel.fit(
        "[bold yellow]Binance Futures Testnet Trading Bot[/]\n"
        "[dim]Python Developer Intern Assignment[/]\n"
        "[cyan]Market  |  Limit  |  Stop-Limit  |  USDT-M Futures[/]",
        border_style="yellow",
        padding=(1, 2),
        title="[bold]TRADING TERMINAL[/]",
        subtitle="v2.0",
    )
    console.print()
    console.print(Align.center(panel))
    console.print()


def show_menu() -> str:
    console.print("[bold cyan]+-----------------------------------------------+[/]")
    console.print("[bold cyan]|[/]  [yellow]1.[/]  Place Order (guided wizard)                [bold cyan]|[/]")
    console.print("[bold cyan]|[/]  [yellow]2.[/]  Quick Place (command-line mode)             [bold cyan]|[/]")
    console.print("[bold cyan]|[/]  [yellow]3.[/]  Live Dashboard                              [bold cyan]|[/]")
    console.print("[bold cyan]|[/]  [yellow]4.[/]  Exit                                        [bold cyan]|[/]")
    console.print("[bold cyan]+-----------------------------------------------+[/]")
    choice = Prompt.ask("[bold yellow]Choose an option", choices=["1", "2", "3", "4"])
    return choice


def show_order_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
    stop_price: float | None = None,
) -> None:
    table = Table(
        title="[bold cyan]Order Request Summary[/]",
        title_justify="left",
        border_style="cyan",
        padding=(0, 2),
    )
    table.add_column("Field", style="yellow", no_wrap=True)
    table.add_column("Value", style="white")
    table.add_row("Symbol", symbol)
    table.add_row("Side", side)
    table.add_row("Type", order_type)
    table.add_row("Quantity", str(quantity))
    if price is not None:
        table.add_row("Price", str(price))
    if stop_price is not None:
        table.add_row("Stop Price", str(stop_price))
    console.print(table)
    console.print()


def show_order_response(response: dict) -> None:
    table = Table(
        title="[bold green]API Response[/]",
        title_justify="left",
        border_style="green",
        padding=(0, 2),
    )
    table.add_column("Field", style="yellow", no_wrap=True)
    table.add_column("Value", style="white")

    fields = [
        ("Order ID", str(response.get("orderId", "N/A"))),
        ("Client ID", response.get("clientOrderId", "N/A")),
        ("Status", response.get("status", "N/A")),
        ("Orig Quantity", response.get("origQty", "0")),
        ("Executed Qty", response.get("executedQty", "0")),
    ]

    if response.get("price", "0.00") not in ("0.00", "0"):
        fields.append(("Price", response["price"]))

    avg_price = response.get("avgPrice")
    if avg_price is not None and avg_price not in ("0", "0.00"):
        fields.append(("Avg Price", avg_price))
    elif response.get("cumQuote") and response.get("executedQty", "0") not in ("0", "0.00"):
        try:
            calc_avg = float(response["cumQuote"]) / float(response["executedQty"])
            fields.append(("Avg Price", f"{calc_avg:.2f} [dim](calculated)[/]"))
        except (ValueError, ZeroDivisionError):
            pass

    if response.get("cumQuote"):
        fields.append(("Cum Quote", response["cumQuote"]))

    for label, value in fields:
        table.add_row(label, value)

    console.print(table)
    console.print()


def show_success() -> None:
    panel = Panel.fit(
        "[bold green]SUCCESS[/]  Order placed successfully!",
        border_style="green",
    )
    console.print(Align.center(panel))


def show_failure(message: str) -> None:
    panel = Panel.fit(
        f"[bold red]FAILED[/]\n{message}",
        border_style="red",
    )
    console.print(Align.center(panel))


def show_error(title: str, message: str, suggestion: str | None = None) -> None:
    text = f"[red]{message}[/]"
    if suggestion:
        text += f"\n\n[bold yellow]Suggested fix:[/] {suggestion}"
    panel = Panel.fit(
        text,
        title=f"[red]{title}[/]",
        border_style="red",
        padding=(1, 2),
    )
    console.print(Align.center(panel))


def ask_order_details() -> dict:
    console.print()
    console.print("[bold cyan]== Interactive Order Wizard ==[/]")
    console.print("[dim]Enter order details below[/]")
    console.print()

    symbol = Prompt.ask("[yellow]Symbol[/]", default="BTCUSDT").strip().upper()
    side = Prompt.ask("[yellow]Side[/]", choices=["BUY", "SELL"])
    order_type = Prompt.ask("[yellow]Order type[/]", choices=["MARKET", "LIMIT", "STOP"])
    quantity = Prompt.ask("[yellow]Quantity[/]")

    price = None
    if order_type in ("LIMIT", "STOP"):
        price = Prompt.ask("[yellow]Price[/]")

    stop_price = None
    if order_type == "STOP":
        stop_price = Prompt.ask("[yellow]Stop price[/]")

    return {
        "symbol": symbol,
        "side": side,
        "order_type": order_type,
        "quantity": quantity,
        "price": price,
        "stop_price": stop_price,
    }



