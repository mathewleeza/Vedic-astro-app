"""
Vedic (sidereal) astrology core calculations using the Swiss Ephemeris.

All longitudes are returned in degrees (0..360) in the SIDEREAL zodiac
using the Lahiri (Chitrapaksha) ayanamsa, which is the standard for
classical Vedic / Parashari astrology.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, asdict
from datetime import datetime, timezone, timedelta
from typing import Dict, List

import swisseph as swe

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]

SIGN_LORDS = [
    "Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury",
    "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter",
]

NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati",
]

# Vimshottari dasha lords cycling through the 27 nakshatras
NAKSHATRA_LORDS = [
    "Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury",
] * 3

DASHA_YEARS = {
    "Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7,
    "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17,
}

PLANETS = {
    "Sun":     swe.SUN,
    "Moon":    swe.MOON,
    "Mars":    swe.MARS,
    "Mercury": swe.MERCURY,
    "Jupiter": swe.JUPITER,
    "Venus":   swe.VENUS,
    "Saturn":  swe.SATURN,
    "Rahu":    swe.MEAN_NODE,   # Mean lunar node (classical Vedic)
}

# Sign-rulership exaltation / debilitation table (sign index 0=Aries)
EXALT = {
    "Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3,
    "Venus": 11, "Saturn": 6, "Rahu": 1, "Ketu": 7,
}
DEBIL = {k: (v + 6) % 12 for k, v in EXALT.items()}

# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass
class PlanetPosition:
    name: str
    longitude: float          # sidereal longitude 0..360
    sign: str
    sign_index: int           # 0..11
    degree_in_sign: float     # 0..30
    nakshatra: str
    nakshatra_pada: int       # 1..4
    nakshatra_lord: str
    house: int                # 1..12 (whole-sign from Lagna)
    retrograde: bool
    dignity: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ChartContext:
    jd_ut: float
    ayanamsa: float
    lagna_longitude: float
    lagna_sign_index: int


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _norm360(x: float) -> float:
    return x % 360.0


def _sign_index(longitude: float) -> int:
    return int(_norm360(longitude) // 30) % 12


def _degree_in_sign(longitude: float) -> float:
    return _norm360(longitude) % 30.0


def _nakshatra_info(longitude: float):
    span = 360.0 / 27.0          # 13°20'
    pada_span = span / 4.0       # 3°20'
    n_index = int(_norm360(longitude) // span) % 27
    pada = int((_norm360(longitude) % span) // pada_span) + 1
    return NAKSHATRAS[n_index], pada, NAKSHATRA_LORDS[n_index], n_index


def _dignity(planet: str, sign_index: int) -> str:
    own = {
        "Sun": [4], "Moon": [3], "Mars": [0, 7], "Mercury": [2, 5],
        "Jupiter": [8, 11], "Venus": [1, 6], "Saturn": [9, 10],
    }
    if planet in EXALT and sign_index == EXALT[planet]:
        return "Exalted"
    if planet in DEBIL and sign_index == DEBIL[planet]:
        return "Debilitated"
    if planet in own and sign_index in own[planet]:
        return "Own sign"
    return "—"


def julian_day_ut(birth_local: datetime, tz_offset_hours: float) -> float:
    """Convert a tz-naive local birth datetime + offset to Julian Day (UT)."""
    ut = birth_local - timedelta(hours=tz_offset_hours)
    hour_decimal = ut.hour + ut.minute / 60.0 + ut.second / 3600.0
    return swe.julday(ut.year, ut.month, ut.day, hour_decimal, swe.GREG_CAL)


# ---------------------------------------------------------------------------
# Core chart computation
# ---------------------------------------------------------------------------

def compute_chart(
    birth_local: datetime,
    tz_offset_hours: float,
    latitude: float,
    longitude: float,
) -> Dict:
    """Compute the sidereal natal chart. Returns a dict with planets, lagna,
    houses, ayanamsa, and a ChartContext suitable for divisional charts."""
    swe.set_sid_mode(swe.SIDM_LAHIRI)  # Chitrapaksha / Lahiri ayanamsa

    jd_ut = julian_day_ut(birth_local, tz_offset_hours)
    ayanamsa = swe.get_ayanamsa_ut(jd_ut)

    flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED

    # --- Ascendant (Lagna) using whole-sign houses ---
    cusps, ascmc = swe.houses_ex(jd_ut, latitude, longitude, b'W', flags)
    lagna_lon = _norm360(ascmc[0])
    lagna_sign = _sign_index(lagna_lon)

    ctx = ChartContext(
        jd_ut=jd_ut,
        ayanamsa=ayanamsa,
        lagna_longitude=lagna_lon,
        lagna_sign_index=lagna_sign,
    )

    # --- Planets ---
    positions: List[PlanetPosition] = []

    for name, code in PLANETS.items():
        xx, _ret = swe.calc_ut(jd_ut, code, flags)
        lon = _norm360(xx[0])
        speed = xx[3]
        si = _sign_index(lon)
        nak, pada, nlord, _ = _nakshatra_info(lon)
        positions.append(PlanetPosition(
            name=name,
            longitude=round(lon, 6),
            sign=SIGNS[si],
            sign_index=si,
            degree_in_sign=round(_degree_in_sign(lon), 4),
            nakshatra=nak,
            nakshatra_pada=pada,
            nakshatra_lord=nlord,
            house=((si - lagna_sign) % 12) + 1,
            retrograde=(name not in ("Sun", "Moon")) and speed < 0,
            dignity=_dignity(name, si),
        ))

    # --- Ketu = Rahu + 180° ---
    rahu = next(p for p in positions if p.name == "Rahu")
    ketu_lon = _norm360(rahu.longitude + 180.0)
    si = _sign_index(ketu_lon)
    nak, pada, nlord, _ = _nakshatra_info(ketu_lon)
    positions.append(PlanetPosition(
        name="Ketu",
        longitude=round(ketu_lon, 6),
        sign=SIGNS[si],
        sign_index=si,
        degree_in_sign=round(_degree_in_sign(ketu_lon), 4),
        nakshatra=nak,
        nakshatra_pada=pada,
        nakshatra_lord=nlord,
        house=((si - lagna_sign) % 12) + 1,
        retrograde=True,  # Ketu is always retrograde
        dignity=_dignity("Ketu", si),
    ))

    # --- Lagna (Ascendant) entry as a "graha" ---
    nak, pada, nlord, _ = _nakshatra_info(lagna_lon)
    lagna_entry = PlanetPosition(
        name="Lagna",
        longitude=round(lagna_lon, 6),
        sign=SIGNS[lagna_sign],
        sign_index=lagna_sign,
        degree_in_sign=round(_degree_in_sign(lagna_lon), 4),
        nakshatra=nak,
        nakshatra_pada=pada,
        nakshatra_lord=nlord,
        house=1,
        retrograde=False,
        dignity="—",
    )

    houses = []
    for h in range(12):
        si = (lagna_sign + h) % 12
        houses.append({
            "house": h + 1,
            "sign": SIGNS[si],
            "sign_index": si,
            "lord": SIGN_LORDS[si],
        })

    return {
        "context": ctx,
        "ayanamsa": ayanamsa,
        "lagna": {
            "longitude": lagna_lon,
            "sign": SIGNS[lagna_sign],
            "sign_index": lagna_sign,
            "degree_in_sign": _degree_in_sign(lagna_lon),
            "nakshatra": lagna_entry.nakshatra,
            "pada": lagna_entry.nakshatra_pada,
        },
        "planets": [p.to_dict() for p in positions],
        "lagna_entry": lagna_entry.to_dict(),
        "houses": houses,
    }


# ---------------------------------------------------------------------------
# Vimshottari Mahadasha (current period)
# ---------------------------------------------------------------------------

def vimshottari_periods(moon_longitude: float, birth_dt_utc: datetime) -> List[Dict]:
    """Return the sequence of Mahadashas with start/end datetimes (UTC)."""
    span = 360.0 / 27.0
    n_index = int(_norm360(moon_longitude) // span) % 27
    pos_in_nak = (_norm360(moon_longitude) % span) / span  # 0..1 elapsed

    start_lord = NAKSHATRA_LORDS[n_index]
    order = list(DASHA_YEARS.keys())
    # rotate so start_lord is first
    while order[0] != start_lord:
        order.append(order.pop(0))

    first_total = DASHA_YEARS[start_lord]
    first_remaining_years = first_total * (1.0 - pos_in_nak)

    periods = []
    cursor = birth_dt_utc - timedelta(days=(first_total - first_remaining_years) * 365.25)
    # First mahadasha "started" at cursor; person enters partway through
    for i, lord in enumerate(order * 12):  # plenty of cycles
        years = DASHA_YEARS[lord]
        end = cursor + timedelta(days=years * 365.25)
        periods.append({
            "lord": lord,
            "start": cursor.isoformat(),
            "end": end.isoformat(),
            "years": years,
        })
        cursor = end
        if cursor.year - birth_dt_utc.year > 120:
            break
    return periods
