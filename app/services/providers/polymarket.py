from typing import List

from app.schemas.market import Market
from app.services.providers.base import MarketProvider
from app.services.polymarket import get_normalized_markets


class PolymarketProvider(MarketProvider):

    @property
    def name(self) -> str:
        return "polymarket"

    async def get_markets(
        self,
        limit: int = 10
    ) -> List[Market]:

        return await get_normalized_markets(limit)