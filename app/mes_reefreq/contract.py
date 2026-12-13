"""CME Micro E-mini S&P 500 contract constants."""
from decimal import Decimal

MES_CONTRACT = {
    "symbol": "MES",
    "exchange": "CME",
    "currency": "USD",
    "multiplier": Decimal("5"),
    "tick_size_points": Decimal("0.25"),
    "tick_value_usd": Decimal("1.25"),
    "point_value_usd": Decimal("5"),
}
