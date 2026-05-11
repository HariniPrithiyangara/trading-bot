"""
cli.py
------
Entry point for the Binance Futures Testnet Trading Bot.

Usage:
    python cli.py market BTCUSDT BUY 0.001
    python cli.py limit  BTCUSDT SELL 0.001 100000
    python cli.py --help

Commands:
    market  Place a MARKET order (executes immediately at best price).
    limit   Place a LIMIT order (executes when market reaches your price).

Design:
- Typer handles argument parsing and generates --help automatically.
- Rich renders all output (success panels, error panels, order tables).
- Validation happens before any network call; errors are shown cleanly.
- sys.exit(1) is called on failure so CI/scripts detect non-zero exit codes.
"""

from __future__ import annotations

import sys
import io
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from bot.orders import OrderManager
from bot.validators import (
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

# ---------------------------------------------------------------------------
# App + console setup
# ---------------------------------------------------------------------------

app = typer.Typer(
    name="trading-bot",
    help="Binance Futures Testnet Trading Bot -- USDT-M",
    rich_markup_mode="rich",
    no_args_is_help=True,
)
# Force UTF-8 safe output on Windows terminals
console = Console(highlight=False)

# Fields to extract from the Binance API response for display
_DISPLAY_FIELDS = [
    "orderId",
    "symbol",
    "status",
    "type",
    "side",
    "price",
    "origQty",
    "executedQty",
    "avgPrice",
    "clientOrderId",
]


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _print_error(message: str) -> None:
    console.print(
        Panel(
            f"[bold red]ERROR:[/bold red] {message}",
            border_style="red",
            expand=False,
        )
    )


def _print_success(message: str) -> None:
    console.print(
        Panel(
            f"[bold green]SUCCESS:[/bold green] {message}",
            border_style="green",
            expand=False,
        )
    )


def _print_order_table(response: dict, title: str) -> None:
    table = Table(
        title=f"[bold]{title}[/bold]",
        show_header=True,
        header_style="bold cyan",
        border_style="bright_black",
    )
    table.add_column("Field", style="cyan", no_wrap=True, min_width=16)
    table.add_column("Value", style="bright_white")

    for field in _DISPLAY_FIELDS:
        value = response.get(field)
        if value is not None:
            table.add_row(field, str(value))

    console.print()
    console.print(table)
    console.print()


def _print_request_summary(
    order_type: str, symbol: str, side: str, quantity: float, price: Optional[float]
) -> None:
    """Print a clearly formatted request summary before placing the order."""
    lines = [
        f"[cyan]Type    :[/cyan]  {order_type}",
        f"[cyan]Symbol  :[/cyan]  {symbol}",
        f"[cyan]Side    :[/cyan]  {'[green]BUY[/green]' if side == 'BUY' else '[red]SELL[/red]'}",
        f"[cyan]Quantity:[/cyan]  {quantity}",
    ]
    if price is not None:
        lines.append(f"[cyan]Price   :[/cyan]  {price}")

    console.print(
        Panel(
            "\n".join(lines),
            title="[bold]Order Request[/bold]",
            border_style="blue",
            expand=False,
        )
    )


def _handle_result(success: bool, result: dict | str, title: str) -> None:
    """Render the result and exit with appropriate code."""
    if success:
        _print_success(f"{title} placed successfully.")
        _print_order_table(result, title)   # type: ignore[arg-type]
    else:
        _print_error(str(result))
        sys.exit(1)


# ---------------------------------------------------------------------------
# CLI commands
# ---------------------------------------------------------------------------

@app.command()
def market(
    symbol: str = typer.Argument(..., help="Trading symbol, e.g. BTCUSDT"),
    side: str = typer.Argument(..., help="Order side: BUY or SELL"),
    quantity: float = typer.Argument(..., help="Order quantity, e.g. 0.001"),
) -> None:
    """
    Place a [bold]MARKET[/bold] order on Binance Futures Testnet.

    Executes immediately at the best available market price.

    Example:
        python cli.py market BTCUSDT BUY 0.001
    """
    try:
        symbol = validate_symbol(symbol)
        side = validate_side(side)
        quantity = validate_quantity(quantity)
    except ValueError as exc:
        _print_error(str(exc))
        raise typer.Exit(code=1)

    _print_request_summary("MARKET", symbol, side, quantity, price=None)

    manager = OrderManager()
    success, result = manager.place_order(symbol, side, "MARKET", quantity)
    _handle_result(success, result, "Market Order")


@app.command()
def limit(
    symbol: str = typer.Argument(..., help="Trading symbol, e.g. BTCUSDT"),
    side: str = typer.Argument(..., help="Order side: BUY or SELL"),
    quantity: float = typer.Argument(..., help="Order quantity, e.g. 0.001"),
    price: float = typer.Argument(..., help="Limit price, e.g. 100000"),
) -> None:
    """
    Place a [bold]LIMIT[/bold] order on Binance Futures Testnet.

    Executes only when the market reaches your specified price.
    Order is GTC (Good Till Cancelled) by default.

    Example:
        python cli.py limit BTCUSDT SELL 0.001 100000
    """
    try:
        symbol = validate_symbol(symbol)
        side = validate_side(side)
        quantity = validate_quantity(quantity)
        price = validate_price("LIMIT", price)  # type: ignore[assignment]
    except ValueError as exc:
        _print_error(str(exc))
        raise typer.Exit(code=1)

    _print_request_summary("LIMIT", symbol, side, quantity, price)

    manager = OrderManager()
    success, result = manager.place_order(symbol, side, "LIMIT", quantity, price)
    _handle_result(success, result, "Limit Order")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app()
