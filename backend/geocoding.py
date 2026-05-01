"""
Geocoding (place name -> lat/lon) and timezone resolution.

Uses:
  - Nominatim (OpenStreetMap) for free, no-API-key geocoding via geopy.
  - timezonefinder for offline, accurate IANA timezone resolution.
"""

from __future__ import annotations
from datetime import datetime
from typing import Optional, Tuple

from geopy.geocoders import Nominatim
from timezonefinder import TimezoneFinder
import zoneinfo

_geocoder = Nominatim(user_agent="vedic-astro-app/1.0")
_tzf = TimezoneFinder()


def geocode_place(query: str) -> Optional[Tuple[float, float, str]]:
    """Return (latitude, longitude, display_name) or None."""
    loc = _geocoder.geocode(query, timeout=10)
    if loc is None:
        return None
    return (loc.latitude, loc.longitude, loc.address)


def timezone_for(lat: float, lon: float) -> Optional[str]:
    """Return IANA timezone name for the given coordinates."""
    return _tzf.timezone_at(lat=lat, lng=lon)


def offset_hours(tz_name: str, when_local: datetime) -> float:
    """Return the UTC offset in hours for a given local datetime in a timezone.
    Correctly handles DST (e.g. US daylight savings) and historical offsets."""
    tz = zoneinfo.ZoneInfo(tz_name)
    aware = when_local.replace(tzinfo=tz)
    delta = aware.utcoffset()
    if delta is None:
        return 0.0
    return delta.total_seconds() / 3600.0
