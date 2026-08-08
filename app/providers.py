"""Price providers.

The rest of the app talks to a `PriceProvider` and never cares where prices
come from. Today we ship `SeedPriceProvider` (deterministic sample data). To go
live, implement the same two methods against a real source (store API, scraper,
affiliate feed) and swap the `provider` singleton at the bottom.
"""
from __future__ import annotations

from typing import Optional, Protocol

from . import data
from .data import Product, Store


class PriceProvider(Protocol):
    def price(self, store: Store, product: Product) -> Optional[float]:
        """Price in CAD, or None if this store doesn't carry the product."""
        ...

    @property
    def is_live(self) -> bool:
        """True for real feeds, False for sample/seed data."""
        ...


class SeedPriceProvider:
    """Illustrative, deterministic prices from data.py."""

    is_live = False

    def price(self, store: Store, product: Product) -> Optional[float]:
        return data.price_for(store, product)


# ----------------------------------------------------------------------------
# Example of what a real provider skeleton would look like (not wired up):
#
# class ScraperPriceProvider:
#     is_live = True
#     def __init__(self, client): self.client = client
#     def price(self, store, product):
#         # map (store.chain, product) -> live lookup, with caching + rate limits
#         return self.client.lookup(store.chain, product.id, near=store.postal)
# ----------------------------------------------------------------------------


provider: PriceProvider = SeedPriceProvider()
