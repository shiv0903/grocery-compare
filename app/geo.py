"""Geo helpers: postal-code lookup + great-circle distance.

Toronto postal codes are looked up two ways:
  1. A few exact full postal codes we care about (e.g. the demo location M5E 0C5).
  2. FSA-level (first 3 chars) centroids as a fallback so *any* downtown-ish
     Toronto code still resolves to a sensible point.

This is deliberately a tiny static table. In production you'd swap this for a
real geocoder (Google/Mapbox/Geocoder.ca) behind the same `geocode()` function.
"""
from __future__ import annotations

from math import radians, sin, cos, asin, sqrt
from typing import Optional, Tuple

# Exact full postal codes (highest priority).
_EXACT: dict[str, Tuple[float, float]] = {
    "M5E0C5": (43.6479, -79.3706),  # The Esplanade / St. Lawrence Market — demo home base
}

# FSA (Forward Sortation Area) centroids for central Toronto.
_FSA: dict[str, Tuple[float, float]] = {
    "M5E": (43.6489, -79.3739),  # St. Lawrence / Esplanade
    "M5A": (43.6543, -79.3606),  # Corktown / Distillery
    "M5B": (43.6572, -79.3789),  # Garden District / Ryerson
    "M5C": (43.6515, -79.3754),  # St. James Town W
    "M5G": (43.6560, -79.3860),  # Discovery District
    "M5H": (43.6497, -79.3833),  # Financial Core
    "M5J": (43.6420, -79.3790),  # Harbourfront / CityPlace
    "M5K": (43.6472, -79.3819),  # TD Centre
    "M5L": (43.6484, -79.3790),  # Commerce Court
    "M5V": (43.6421, -79.3936),  # Entertainment District / CityPlace W
    "M5T": (43.6540, -79.4000),  # Kensington / Chinatown
    "M5S": (43.6629, -79.3957),  # U of T / Harbord
    "M5R": (43.6725, -79.4050),  # Yorkville W / Annex
    "M4W": (43.6796, -79.3777),  # Rosedale
    "M4X": (43.6679, -79.3689),  # Cabbagetown
    "M4Y": (43.6656, -79.3831),  # Church-Wellesley
    "M4M": (43.6595, -79.3400),  # Riverside / Leslieville
}

# Absolute fallback: downtown Toronto core.
_DEFAULT = (43.6489, -79.3739)


def normalize_postal(code: str) -> str:
    """Uppercase and strip spaces: 'm5e 0c5' -> 'M5E0C5'."""
    return "".join(ch for ch in (code or "").upper() if ch.isalnum())


def geocode(postal: str) -> Tuple[Tuple[float, float], bool]:
    """Return ((lat, lng), exact) for a postal code.

    `exact` is True when we matched a known point, False when we fell back to
    the downtown default (so callers can warn the user).
    """
    key = normalize_postal(postal)
    if key in _EXACT:
        return _EXACT[key], True
    fsa = key[:3]
    if fsa in _FSA:
        return _FSA[fsa], True
    return _DEFAULT, False


def haversine_km(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    """Great-circle distance between two (lat, lng) points, in kilometres."""
    lat1, lon1 = a
    lat2, lon2 = b
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 2 * 6371.0088 * asin(sqrt(h))


def walking_minutes(km: float) -> int:
    """Rough walking time at ~5 km/h."""
    return round(km / 5.0 * 60)
