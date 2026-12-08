from abc import ABC, abstractmethod
from typing import List

from app.schemas.market import Market


class MarketProvider(ABC):

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    async def get_markets(
        self,
        limit: int = 10
    ) -> List[Market]:
        pass