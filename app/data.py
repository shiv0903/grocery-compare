"""Seed data: Toronto grocery stores, product catalog, and a price matrix.

IMPORTANT — the prices here are ILLUSTRATIVE SAMPLE DATA, not live prices.
They are generated deterministically from each chain's real-world pricing
*positioning* (discount vs. premium) so the comparison engine has realistic,
stable numbers to work with. Store names/addresses/locations are real places
near postal code M5E 0C5 in downtown Toronto.

To go live, replace `PriceProvider` in providers.py with something that pulls
real prices — nothing else in the app needs to change.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Optional


# --------------------------------------------------------------------------- #
# Stores — real locations near M5E 0C5 (The Esplanade / St. Lawrence Market)
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Store:
    id: str
    name: str
    chain: str
    address: str
    lat: float
    lng: float
    hours: str
    # Per-category price multiplier expressing this chain's positioning.
    # 1.00 == baseline; <1 cheaper, >1 pricier.
    category_mult: dict = field(default_factory=dict)
    overall_mult: float = 1.0
    # Product ids this store does NOT carry (to demo missing-item handling).
    not_carried: frozenset = frozenset()


STORES: list[Store] = [
    Store(
        id="rabba-front",
        name="Rabba Fine Foods",
        chain="Rabba",
        address="106 Front St E, Toronto",
        lat=43.6497, lng=-79.3690,
        hours="Open 24 hours",
        overall_mult=1.20,
        category_mult={"produce": 1.15, "meat": 1.18, "pantry": 1.22},
        not_carried=frozenset({"potatoes-10lb", "olive-oil-1l", "salmon-fillet-lb", "shrimp-340g"}),
    ),
    Store(
        id="metro-front",
        name="Metro",
        chain="Metro",
        address="87 Front St E, Toronto",
        lat=43.6486, lng=-79.3719,
        hours="8am – 10pm",
        overall_mult=1.05,
        category_mult={"produce": 1.03, "meat": 1.06},
    ),
    Store(
        id="farmboy-esplanade",
        name="Farm Boy",
        chain="Farm Boy",
        address="25 The Esplanade, Toronto",
        lat=43.6470, lng=-79.3735,
        hours="8am – 10pm",
        overall_mult=1.03,
        category_mult={"produce": 0.98, "meat": 1.02, "bakery": 0.95},
    ),
    Store(
        id="stlawrence-market",
        name="St. Lawrence Market",
        chain="St. Lawrence Market",
        address="93 Front St E, Toronto",
        lat=43.6488, lng=-79.3716,
        hours="Tue–Sat, closed Sun/Mon",
        overall_mult=1.00,
        category_mult={"produce": 0.90, "meat": 0.95, "dairy": 1.05, "bakery": 0.92, "seafood": 0.90},
        not_carried=frozenset({"orange-juice-175", "spaghetti-900g", "sugar-2kg"}),
    ),
    Store(
        id="loblaws-jarvis",
        name="Loblaws (Lower Jarvis)",
        chain="Loblaws",
        address="10 Lower Jarvis St, Toronto",
        lat=43.6467, lng=-79.3688,
        hours="7am – 10pm",
        overall_mult=1.02,
        category_mult={"produce": 1.00, "meat": 1.00},
    ),
    Store(
        id="loblaws-carlton",
        name="Loblaws (Maple Leaf Gardens)",
        chain="Loblaws",
        address="60 Carlton St, Toronto",
        lat=43.6626, lng=-79.3800,
        hours="7am – 11pm",
        overall_mult=1.02,
        category_mult={"produce": 1.00, "meat": 1.00},
    ),
    Store(
        id="tt-cherry",
        name="T&T Supermarket",
        chain="T&T",
        address="222 Cherry St, Toronto",
        lat=43.6520, lng=-79.3540,
        hours="9am – 10pm",
        overall_mult=0.95,
        category_mult={"produce": 0.85, "meat": 0.90, "pantry": 0.88, "dairy": 1.00, "seafood": 0.88},
    ),
    Store(
        id="nofrills-church",
        name="No Frills",
        chain="No Frills",
        address="65 Dundas St E, Toronto",
        lat=43.6567, lng=-79.3780,
        hours="8am – 10pm",
        overall_mult=0.90,
        category_mult={"produce": 0.92, "pantry": 0.88, "meat": 0.93},
    ),
    Store(
        id="freshco-kinge",
        name="FreshCo",
        chain="FreshCo",
        address="434 King St E, Toronto",
        lat=43.6555, lng=-79.3600,
        hours="8am – 9pm",
        overall_mult=0.91,
        category_mult={"produce": 0.90, "pantry": 0.89},
    ),
    Store(
        id="longos-maple",
        name="Longo's (Maple Leaf Square)",
        chain="Longo's",
        address="15 York St, Toronto",
        lat=43.6435, lng=-79.3790,
        hours="7am – 10pm",
        overall_mult=1.10,
        category_mult={"produce": 1.05, "meat": 1.08, "bakery": 1.06},
    ),
]


# --------------------------------------------------------------------------- #
# Product catalog
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Product:
    id: str
    name: str
    category: str
    unit: str          # the sold unit, e.g. "4 L jug", "per lb"
    icon: str
    base_price: float  # baseline CAD price before store positioning


PRODUCTS: list[Product] = [
    Product("milk-2pct-4l", "2% Milk", "dairy", "4 L jug", "🥛", 5.99),
    Product("eggs-dozen", "Large Eggs", "dairy", "dozen", "🥚", 4.29),
    Product("butter-454g", "Butter", "dairy", "454 g", "🧈", 5.49),
    Product("cheddar-400g", "Cheddar Cheese", "dairy", "400 g block", "🧀", 6.99),
    Product("bread-white", "White Bread", "bakery", "675 g loaf", "🍞", 3.29),
    Product("bananas-lb", "Bananas", "produce", "per lb", "🍌", 0.79),
    Product("apples-gala-lb", "Gala Apples", "produce", "per lb", "🍎", 1.79),
    Product("tomatoes-lb", "Tomatoes", "produce", "per lb", "🍅", 1.99),
    Product("onions-3lb", "Yellow Onions", "produce", "3 lb bag", "🧅", 3.49),
    Product("potatoes-10lb", "Russet Potatoes", "produce", "10 lb bag", "🥔", 5.99),
    Product("chicken-breast-lb", "Chicken Breast", "meat", "per lb", "🍗", 6.99),
    Product("ground-beef-lb", "Lean Ground Beef", "meat", "per lb", "🥩", 5.99),
    Product("rice-basmati-2kg", "Basmati Rice", "pantry", "2 kg", "🍚", 10.99),
    Product("spaghetti-900g", "Spaghetti", "pantry", "900 g", "🍝", 2.49),
    Product("olive-oil-1l", "Olive Oil", "pantry", "1 L", "🫒", 12.99),
    Product("sugar-2kg", "Granulated Sugar", "pantry", "2 kg", "🍬", 3.99),
    Product("orange-juice-175", "Orange Juice", "beverages", "1.75 L", "🧃", 4.99),
    Product("coffee-ground-300g", "Ground Coffee", "beverages", "300 g", "☕", 8.99),
    # Seafood
    Product("salmon-fillet-lb", "Atlantic Salmon", "seafood", "per lb", "🐟", 12.99),
    Product("shrimp-340g", "Frozen Shrimp", "seafood", "340 g", "🦐", 11.99),
    # More dairy / meat / produce / pantry
    Product("yogurt-greek-750g", "Greek Yogurt", "dairy", "750 g", "🥣", 4.99),
    Product("chicken-thighs-lb", "Chicken Thighs", "meat", "per lb", "🍖", 4.49),
    Product("avocado-each", "Avocado", "produce", "each", "🥑", 1.49),
    Product("spinach-142g", "Baby Spinach", "produce", "142 g box", "🥬", 3.99),
    Product("carrots-2lb", "Carrots", "produce", "2 lb bag", "🥕", 2.29),
    Product("oranges-lb", "Oranges", "produce", "per lb", "🍊", 1.49),
    Product("strawberries-1lb", "Strawberries", "produce", "1 lb", "🍓", 4.99),
    Product("peanut-butter-1kg", "Peanut Butter", "pantry", "1 kg", "🥜", 5.99),
]

PRODUCTS_BY_ID = {p.id: p for p in PRODUCTS}
STORES_BY_ID = {s.id: s for s in STORES}


# --------------------------------------------------------------------------- #
# Deterministic price generation
# --------------------------------------------------------------------------- #
def _jitter(store_id: str, product_id: str) -> float:
    """Stable per-(store, product) multiplier in ~[0.95, 1.05].

    Uses a hash so results never change between runs (important for a demo),
    while still giving each store its own little quirks per item.
    """
    h = hashlib.sha256(f"{store_id}:{product_id}".encode()).hexdigest()
    frac = int(h[:8], 16) / 0xFFFFFFFF  # 0..1
    return 0.95 + frac * 0.10


def price_for(store: Store, product: Product) -> Optional[float]:
    """Illustrative price for a product at a store, or None if not carried."""
    if product.id in store.not_carried:
        return None
    cat_mult = store.category_mult.get(product.category, 1.0)
    raw = product.base_price * store.overall_mult * cat_mult * _jitter(store.id, product.id)
    # Round to a realistic .x9 / .x5 feel.
    return round(raw + 0.005, 2)
