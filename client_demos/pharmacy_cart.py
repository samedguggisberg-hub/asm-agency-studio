from collections.abc import Iterable, Mapping
from decimal import Decimal


def calculate_cart_total(
    selected_items: Iterable[str], catalog_items: Mapping[str, Decimal]
) -> Decimal:
    return sum((catalog_items[item] for item in selected_items), Decimal("0"))


def format_currency(amount: Decimal, currency: str = "") -> str:
    formatted = f"{amount:,.2f}"
    return f"{currency} {formatted}" if currency else formatted
