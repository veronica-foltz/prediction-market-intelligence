from app.services.providers.base import MarketProvider
from app.services.providers.polymarket import PolymarketProvider
from app.services.providers.kalshi import KalshiProvider


PROVIDERS = {
    "polymarket": PolymarketProvider(),
    "kalshi": KalshiProvider()
}


def get_provider(name: str) -> MarketProvider:

    name = name.lower()

    if name not in PROVIDERS:
        raise ValueError(f"Unsupported provider: {name}")

    return PROVIDERS[name]


def list_providers():
    return list(PROVIDERS.keys())