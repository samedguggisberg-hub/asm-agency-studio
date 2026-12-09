from decimal import Decimal

from client_demos.pharmacy_cart import calculate_cart_total, format_currency


def test_cart_total_uses_exact_decimal_amounts():
    catalog = {
        "Consultation": Decimal("20.10"),
        "Delivery": Decimal("25.25"),
        "Test": Decimal("35.00"),
    }

    assert calculate_cart_total(["Consultation", "Delivery"], catalog) == Decimal(
        "45.35"
    )
    assert calculate_cart_total([], catalog) == Decimal("0")


def test_currency_formatting_supports_ghs_usd_and_unlabeled_values():
    assert format_currency(Decimal("1234.5"), "GHS") == "GHS 1,234.50"
    assert format_currency(Decimal("80"), "USD") == "USD 80.00"
    assert format_currency(Decimal("2.5")) == "2.50"
