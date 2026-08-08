"""Ranking logic: turn store prices + distances into recommendations.

Two rankings are exposed because they answer different questions:

  * "cheapest"    -> lowest sticker price, ignoring how far you'd travel.
  * "best value"  -> price plus a convenience penalty for distance, so a store
                     that's 3c cheaper but a 40-minute walk away doesn't win.

The convenience penalty is intentionally simple and transparent: the first
`FREE_KM` of distance is free, then every extra km adds `PENALTY_PER_KM` to the
*effective* cost used only for ranking (never shown as a real price).
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Optional

from .data import Product, Store, STORES
from .geo import haversine_km, walking_minutes
from .providers import provider

FREE_KM = 1.0
PENALTY_PER_KM = 0.60  # CAD per km beyond FREE_KM, for ranking only


@dataclass
class Offer:
    store_id: str
    store_name: str
    chain: str
    address: str
    hours: str
    price: Optional[float]      # None -> not carried
    distance_km: float
    walk_min: int
    effective_cost: Optional[float]  # price + convenience penalty (ranking only)
    in_stock: bool

    def dict(self) -> dict:
        return asdict(self)


def _convenience_penalty(distance_km: float) -> float:
    return max(0.0, distance_km - FREE_KM) * PENALTY_PER_KM


def build_offers(product: Product, origin: tuple[float, float]) -> list[Offer]:
    offers: list[Offer] = []
    for store in STORES:
        price = provider.price(store, product)
        dist = haversine_km(origin, (store.lat, store.lng))
        eff = None if price is None else round(price + _convenience_penalty(dist), 2)
        offers.append(
            Offer(
                store_id=store.id,
                store_name=store.name,
                chain=store.chain,
                address=store.address,
                hours=store.hours,
                price=price,
                distance_km=round(dist, 2),
                walk_min=walking_minutes(dist),
                effective_cost=eff,
                in_stock=price is not None,
            )
        )
    return offers


def rank_offers(offers: list[Offer]) -> dict:
    """Sort offers and pick the cheapest + best-value stores."""
    available = [o for o in offers if o.in_stock]
    by_price = sorted(available, key=lambda o: o.price)          # type: ignore[arg-type]
    by_value = sorted(available, key=lambda o: o.effective_cost)  # type: ignore[arg-type]

    cheapest = by_price[0] if by_price else None
    best_value = by_value[0] if by_value else None

    savings = None
    if len(by_price) >= 2 and cheapest:
        savings = round(by_price[-1].price - cheapest.price, 2)  # type: ignore[operator]

    # Offers returned sorted by price, but flagged with the recommendations.
    return {
        "offers": [o.dict() for o in by_price] + [o.dict() for o in offers if not o.in_stock],
        "cheapest_store_id": cheapest.store_id if cheapest else None,
        "best_value_store_id": best_value.store_id if best_value else None,
        "max_savings": savings,
    }


@dataclass
class BasketLine:
    product_id: str
    name: str
    icon: str
    unit: str
    qty: int
    price: Optional[float]        # unit price at this store
    line_total: Optional[float]   # price * qty
    in_stock: bool


def build_basket(items: list[dict], origin: tuple[float, float]) -> dict:
    """items: [{product_id, qty}]. Returns per-store totals + ranking."""
    from .data import PRODUCTS_BY_ID

    # Resolve requested products/quantities up front.
    resolved: list[tuple[Product, int]] = []
    for it in items:
        p = PRODUCTS_BY_ID.get(it.get("product_id", ""))
        if not p:
            continue
        qty = max(1, int(it.get("qty", 1)))
        resolved.append((p, qty))

    store_results = []
    for store in STORES:
        dist = haversine_km(origin, (store.lat, store.lng))
        lines: list[BasketLine] = []
        subtotal = 0.0
        missing = 0
        for product, qty in resolved:
            price = provider.price(store, product)
            in_stock = price is not None
            line_total = round(price * qty, 2) if in_stock else None
            if in_stock:
                subtotal += line_total  # type: ignore[operator]
            else:
                missing += 1
            lines.append(
                BasketLine(
                    product_id=product.id, name=product.name, icon=product.icon,
                    unit=product.unit, qty=qty, price=price,
                    line_total=line_total, in_stock=in_stock,
                )
            )
        subtotal = round(subtotal, 2)
        eff = round(subtotal + _convenience_penalty(dist), 2)
        store_results.append({
            "store_id": store.id,
            "store_name": store.name,
            "chain": store.chain,
            "address": store.address,
            "hours": store.hours,
            "distance_km": round(dist, 2),
            "walk_min": walking_minutes(dist),
            "subtotal": subtotal,
            "effective_cost": eff,
            "missing_count": missing,
            "complete": missing == 0,
            "lines": [asdict(ln) for ln in lines],
        })

    # Rank: prefer stores that have everything, then by subtotal / value.
    complete = [s for s in store_results if s["complete"]]
    ranked_price = sorted(complete or store_results, key=lambda s: s["subtotal"])
    ranked_value = sorted(complete or store_results, key=lambda s: s["effective_cost"])

    cheapest = ranked_price[0] if ranked_price else None
    best_value = ranked_value[0] if ranked_value else None
    savings = None
    if len(ranked_price) >= 2 and cheapest:
        savings = round(ranked_price[-1]["subtotal"] - cheapest["subtotal"], 2)

    return {
        "stores": sorted(store_results, key=lambda s: (not s["complete"], s["subtotal"])),
        "cheapest_store_id": cheapest["store_id"] if cheapest else None,
        "best_value_store_id": best_value["store_id"] if best_value else None,
        "max_savings": savings,
        "item_count": sum(q for _, q in resolved),
    }
