# 🛒 GroceryScout

Compare grocery prices across Toronto stores near you and find the **cheapest** option —
and the **best value** once you factor in how far you'd have to travel.

Built as a portfolio side project: a Python (FastAPI) backend + a lightweight vanilla-JS
frontend, styled to match [shivkantkumar.com](https://www.linkedin.com/in/shiv-kant).

![stack](https://img.shields.io/badge/backend-FastAPI-6366f1) ![python](https://img.shields.io/badge/python-3.12-a855f7)

---

## What it does

- **Single-item compare** — pick any grocery item and see its price at every nearby store,
  ranked cheapest-first, with distance and walking time from your postal code.
- **Basket compare** — build a shopping list and see the **total at each store**, who's
  cheapest overall, your savings vs. the priciest, and which stores are missing items.
- **Location-aware** — enter a postal code (default `M5E 0C5`, downtown Toronto). Distances
  are computed with the haversine formula from that point.
- **Two rankings**:
  - **Cheapest** — lowest sticker price.
  - **Best value near you** — price + a transparent convenience penalty for distance, so a
    store that's a few cents cheaper but a long walk away doesn't automatically win.

## ⚠️ About the price data

There is **no free public API** for live prices from Canadian grocery chains, so this app
ships with **illustrative sample prices**. They're generated deterministically from each
chain's real-world pricing *positioning* (discount vs. premium) — realistic and stable, but
**not live store prices**. This is stated plainly in the UI.

Store **names, addresses, and locations are real** places near `M5E 0C5`.

The price feed is isolated behind a `PriceProvider` interface
([`app/providers.py`](app/providers.py)). To go live, implement that interface against a real
source (a store API, a scraper, or an affiliate feed) and swap one line — nothing else in the
app changes.

## Architecture

```
app/
  main.py       FastAPI app + JSON API + static file serving
  data.py       Stores, product catalog, deterministic sample-price matrix
  geo.py        Postal-code lookup + haversine distance + walk time
  scoring.py    Offer building, ranking, and basket totalling
  providers.py  PriceProvider interface (swap seed data for a live feed here)
static/
  index.html / styles.css / app.js   Frontend (no build step, no framework)
```

### API

| Method | Endpoint | Purpose |
|-------|----------|---------|
| GET  | `/api/meta` | Stores, products count, data-source flag, scoring config |
| GET  | `/api/stores?postal=` | Stores with distance from a postal code |
| GET  | `/api/products?q=&category=` | Searchable product catalog |
| GET  | `/api/compare?product_id=&postal=` | Price comparison for one item |
| POST | `/api/basket` | `{postal, items:[{product_id, qty}]}` → basket comparison |

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows  (source .venv/bin/activate on macOS/Linux)
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000

## Deploy (Railway)

This repo includes a `Dockerfile` and `railway.json`. On Railway:

1. Create a new project from this repo (it auto-detects the Dockerfile).
2. Railway sets `$PORT`; the container already binds to it.
3. Deploy — you'll get a `*.up.railway.app` URL to link from the portfolio site.

---

*Store names & locations are real. Prices are illustrative sample data for demonstration.*
