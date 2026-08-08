"""GroceryScout — FastAPI backend.

Endpoints
  GET  /api/health
  GET  /api/meta                      -> stores, products, config, data-source flag
  GET  /api/stores?postal=            -> stores with distance from the postal code
  GET  /api/products?q=&category=     -> product catalog (searchable)
  GET  /api/compare?product_id=&postal=   -> price comparison for one item
  POST /api/basket   {postal, items}  -> total-basket comparison across stores

Static frontend is served from ../static at /.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import scoring
from .data import PRODUCTS, PRODUCTS_BY_ID, STORES
from .geo import geocode, haversine_km, walking_minutes
from .providers import provider

app = FastAPI(title="GroceryScout", version="1.0.0")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
DEFAULT_POSTAL = "M5E 0C5"


def _origin(postal: str):
    (lat, lng), exact = geocode(postal)
    return (lat, lng), exact


@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/api/meta")
def meta():
    return {
        "default_postal": DEFAULT_POSTAL,
        "data_source": {
            "is_live": provider.is_live,
            "label": "Live prices" if provider.is_live else "Illustrative sample prices",
            "note": (
                "Prices are realistic illustrative samples based on each chain's "
                "pricing positioning — not live store prices. Store names and "
                "locations are real places near M5E 0C5."
            ),
        },
        "scoring": {
            "free_km": scoring.FREE_KM,
            "penalty_per_km": scoring.PENALTY_PER_KM,
        },
        "categories": sorted({p.category for p in PRODUCTS}),
        "product_count": len(PRODUCTS),
        "store_count": len(STORES),
    }


@app.get("/api/stores")
def list_stores(postal: str = Query(DEFAULT_POSTAL)):
    (lat, lng), exact = _origin(postal)
    out = []
    for s in STORES:
        dist = haversine_km((lat, lng), (s.lat, s.lng))
        out.append({
            "id": s.id, "name": s.name, "chain": s.chain, "address": s.address,
            "hours": s.hours, "lat": s.lat, "lng": s.lng,
            "distance_km": round(dist, 2), "walk_min": walking_minutes(dist),
        })
    out.sort(key=lambda x: x["distance_km"])
    return {"postal": postal, "exact_match": exact, "origin": {"lat": lat, "lng": lng}, "stores": out}


@app.get("/api/products")
def list_products(q: Optional[str] = None, category: Optional[str] = None):
    items = PRODUCTS
    if category:
        items = [p for p in items if p.category == category]
    if q:
        ql = q.lower().strip()
        items = [p for p in items if ql in p.name.lower() or ql in p.category.lower()]
    return {
        "products": [
            {"id": p.id, "name": p.name, "category": p.category,
             "unit": p.unit, "icon": p.icon, "base_price": p.base_price}
            for p in items
        ]
    }


@app.get("/api/compare")
def compare(product_id: str, postal: str = Query(DEFAULT_POSTAL)):
    product = PRODUCTS_BY_ID.get(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Unknown product_id")
    (lat, lng), exact = _origin(postal)
    offers = scoring.build_offers(product, (lat, lng))
    result = scoring.rank_offers(offers)
    return {
        "product": {"id": product.id, "name": product.name, "unit": product.unit,
                    "icon": product.icon, "category": product.category},
        "postal": postal,
        "exact_match": exact,
        "is_live": provider.is_live,
        **result,
    }


class BasketItem(BaseModel):
    product_id: str
    qty: int = 1


class BasketRequest(BaseModel):
    postal: str = DEFAULT_POSTAL
    items: list[BasketItem]


@app.post("/api/basket")
def basket(req: BasketRequest):
    if not req.items:
        raise HTTPException(status_code=400, detail="Basket is empty")
    (lat, lng), exact = _origin(req.postal)
    result = scoring.build_basket([i.model_dump() for i in req.items], (lat, lng))
    return {"postal": req.postal, "exact_match": exact, "is_live": provider.is_live, **result}


# --------------------------------------------------------------------------- #
# Static frontend
# --------------------------------------------------------------------------- #
@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


if STATIC_DIR.exists():
    app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="static")
