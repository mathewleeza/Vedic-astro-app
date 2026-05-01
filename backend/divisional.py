"""
Vedic divisional (varga) chart computations following Parashara's
Brihat Parashara Hora Shastra (BPHS).

Each function takes a sidereal longitude (0..360) and returns the
sign-index (0=Aries .. 11=Pisces) the planet occupies in that varga.

Implemented vargas:
  D1 Rasi, D2 Hora, D3 Drekkana, D4 Chaturthamsa, D5 Panchamsa,
  D6 Shashtamsa, D7 Saptamsa, D8 Ashtamsa, D9 Navamsa, D10 Dasamsa,
  D11 Rudramsa, D12 Dwadasamsa, D16 Shodasamsa, D20 Vimsamsa,
  D24 Chaturvimsamsa, D27 Bhamsa, D30 Trimsamsa, D40 Khavedamsa,
  D45 Akshavedamsa, D60 Shashtiamsa.
"""

from __future__ import annotations
from typing import Callable, Dict, List

SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]


def _sign_index(lon: float) -> int:
    return int((lon % 360.0) // 30) % 12


def _deg_in_sign(lon: float) -> float:
    return (lon % 360.0) % 30.0


# ---------------------------------------------------------------------------
# Generic equal-part divisional helper.
# Each varga divides the 30° sign into N equal parts; the resulting sign
# is determined by the start-sign and the rotation rule for that varga.
# ---------------------------------------------------------------------------

def _equal_parts(lon: float, n_parts: int, start_rule: Callable[[int], int]) -> int:
    s = _sign_index(lon)
    part = int(_deg_in_sign(lon) // (30.0 / n_parts))
    start = start_rule(s) % 12
    return (start + part) % 12


# Rule helpers for various vargas
def _movable_fixed_dual(s: int, fn_m, fn_f, fn_d) -> int:
    # 0,3,6,9 movable; 1,4,7,10 fixed; 2,5,8,11 dual
    kind = s % 3
    return (fn_m if kind == 0 else fn_f if kind == 1 else fn_d)(s)


def _odd_even(s: int, fn_odd, fn_even) -> int:
    return fn_odd(s) if s % 2 == 0 else fn_even(s)


# ---------------------------------------------------------------------------
# Specific vargas
# ---------------------------------------------------------------------------

def d1_rasi(lon: float) -> int:
    return _sign_index(lon)


def d2_hora(lon: float) -> int:
    """First half of odd signs -> Leo (Sun's hora); second half -> Cancer (Moon).
    Even signs are reversed."""
    s = _sign_index(lon)
    deg = _deg_in_sign(lon)
    odd = (s % 2 == 0)  # Aries(0) is odd in Vedic terms
    if odd:
        return 4 if deg < 15 else 3   # Leo / Cancer
    else:
        return 3 if deg < 15 else 4   # Cancer / Leo


def d3_drekkana(lon: float) -> int:
    """0-10°: same sign; 10-20°: 5th from it; 20-30°: 9th from it."""
    s = _sign_index(lon)
    deg = _deg_in_sign(lon)
    if deg < 10:
        return s
    elif deg < 20:
        return (s + 4) % 12
    else:
        return (s + 8) % 12


def d4_chaturthamsa(lon: float) -> int:
    """7.5° each part; counted from the sign itself, then 4th, 7th, 10th."""
    s = _sign_index(lon)
    part = int(_deg_in_sign(lon) // 7.5)
    offsets = [0, 3, 6, 9]
    return (s + offsets[part]) % 12


def d5_panchamsa(lon: float) -> int:
    """Each part 6°. Odd signs from Aries; even signs from Libra."""
    s = _sign_index(lon)
    part = int(_deg_in_sign(lon) // 6.0)
    start = 0 if s % 2 == 0 else 6
    return (start + part) % 12


def d6_shashtamsa(lon: float) -> int:
    """Each part 5°. Odd from Aries; even from Taurus."""
    s = _sign_index(lon)
    part = int(_deg_in_sign(lon) // 5.0)
    start = 0 if s % 2 == 0 else 1
    return (start + part) % 12


def d7_saptamsa(lon: float) -> int:
    """30/7 ° per part. Odd signs start from itself; even from 7th."""
    s = _sign_index(lon)
    part = int(_deg_in_sign(lon) // (30.0 / 7.0))
    start = s if s % 2 == 0 else (s + 6) % 12
    return (start + part) % 12


def d8_ashtamsa(lon: float) -> int:
    """3.75° per part. Movable: from Aries; Fixed: from Leo; Dual: from Sagittarius."""
    s = _sign_index(lon)
    part = int(_deg_in_sign(lon) // 3.75)
    kind = s % 3
    start = 0 if kind == 0 else 4 if kind == 1 else 8
    return (start + part) % 12


def d9_navamsa(lon: float) -> int:
    """3°20' per part. Movable: from itself; Fixed: from 9th; Dual: from 5th."""
    s = _sign_index(lon)
    part = int(_deg_in_sign(lon) // (30.0 / 9.0))
    kind = s % 3
    start = s if kind == 0 else (s + 8) % 12 if kind == 1 else (s + 4) % 12
    return (start + part) % 12


def d10_dasamsa(lon: float) -> int:
    """3° per part. Odd signs from itself; even signs from the 9th."""
    s = _sign_index(lon)
    part = int(_deg_in_sign(lon) // 3.0)
    start = s if s % 2 == 0 else (s + 8) % 12
    return (start + part) % 12


def d11_rudramsa(lon: float) -> int:
    """30/11 ° per part. Counted from Aries (BPHS-style)."""
    return _equal_parts(lon, 11, lambda s: 0)


def d12_dwadasamsa(lon: float) -> int:
    """2.5° per part, counted from the sign itself."""
    s = _sign_index(lon)
    part = int(_deg_in_sign(lon) // 2.5)
    return (s + part) % 12


def d16_shodasamsa(lon: float) -> int:
    """1°52'30" per part. Movable: from Aries; Fixed: from Leo; Dual: from Sagittarius."""
    s = _sign_index(lon)
    part = int(_deg_in_sign(lon) // (30.0 / 16.0))
    kind = s % 3
    start = 0 if kind == 0 else 4 if kind == 1 else 8
    return (start + part) % 12


def d20_vimsamsa(lon: float) -> int:
    """1.5° per part. Movable: from Aries; Fixed: from Sagittarius; Dual: from Leo."""
    s = _sign_index(lon)
    part = int(_deg_in_sign(lon) // 1.5)
    kind = s % 3
    start = 0 if kind == 0 else 8 if kind == 1 else 4
    return (start + part) % 12


def d24_chaturvimsamsa(lon: float) -> int:
    """1.25° per part. Odd signs from Leo; even signs from Cancer."""
    s = _sign_index(lon)
    part = int(_deg_in_sign(lon) // 1.25)
    start = 4 if s % 2 == 0 else 3
    return (start + part) % 12


def d27_bhamsa(lon: float) -> int:
    """30/27 ° per part. Fiery (Ar,Le,Sa) from Aries; Earthy from Cancer;
    Airy from Libra; Watery from Capricorn."""
    s = _sign_index(lon)
    part = int(_deg_in_sign(lon) // (30.0 / 27.0))
    starts = [0, 3, 6, 9]   # by element index
    elem = s % 4
    return (starts[elem] + part) % 12


def d30_trimsamsa(lon: float) -> int:
    """Unequal: BPHS rule using the 5 non-Moon/Sun planets' rulerships.
    Odd signs:  Mars 0-5 -> Aries; Saturn 5-10 -> Aquarius;
                Jupiter 10-18 -> Sagittarius; Mercury 18-25 -> Gemini;
                Venus 25-30 -> Libra.
    Even signs: Venus 0-5 -> Taurus; Mercury 5-12 -> Virgo;
                Jupiter 12-20 -> Pisces; Saturn 20-25 -> Capricorn;
                Mars 25-30 -> Scorpio."""
    s = _sign_index(lon)
    deg = _deg_in_sign(lon)
    if s % 2 == 0:  # odd
        if deg < 5:    return 0
        if deg < 10:   return 10
        if deg < 18:   return 8
        if deg < 25:   return 2
        return 6
    else:  # even
        if deg < 5:    return 1
        if deg < 12:   return 5
        if deg < 20:   return 11
        if deg < 25:   return 9
        return 7


def d40_khavedamsa(lon: float) -> int:
    """0.75° per part. Odd signs from Aries; even signs from Libra."""
    return _equal_parts(lon, 40, lambda s: 0 if s % 2 == 0 else 6)


def d45_akshavedamsa(lon: float) -> int:
    """30/45 ° per part. Movable: Aries; Fixed: Leo; Dual: Sagittarius."""
    def start(s):
        kind = s % 3
        return 0 if kind == 0 else 4 if kind == 1 else 8
    return _equal_parts(lon, 45, start)


def d60_shashtiamsa(lon: float) -> int:
    """0.5° per part counted from the sign itself."""
    s = _sign_index(lon)
    part = int(_deg_in_sign(lon) // 0.5)
    return (s + part) % 12


# Registry
VARGAS = [
    ("D1",  "Rasi (Birth chart)",       d1_rasi),
    ("D2",  "Hora (Wealth)",            d2_hora),
    ("D3",  "Drekkana (Siblings)",      d3_drekkana),
    ("D4",  "Chaturthamsa (Fortune/Property)", d4_chaturthamsa),
    ("D5",  "Panchamsa (Fame/Power)",   d5_panchamsa),
    ("D6",  "Shashtamsa (Health)",      d6_shashtamsa),
    ("D7",  "Saptamsa (Children)",      d7_saptamsa),
    ("D8",  "Ashtamsa (Sudden events)", d8_ashtamsa),
    ("D9",  "Navamsa (Spouse/Dharma)",  d9_navamsa),
    ("D10", "Dasamsa (Career)",         d10_dasamsa),
    ("D11", "Rudramsa (Destruction)",   d11_rudramsa),
    ("D12", "Dwadasamsa (Parents)",     d12_dwadasamsa),
    ("D16", "Shodasamsa (Vehicles/Comforts)", d16_shodasamsa),
    ("D20", "Vimsamsa (Spiritual progress)",  d20_vimsamsa),
    ("D24", "Chaturvimsamsa (Education)",     d24_chaturvimsamsa),
    ("D27", "Bhamsa / Nakshatramsa (Strengths/weaknesses)", d27_bhamsa),
    ("D30", "Trimsamsa (Misfortunes/character)", d30_trimsamsa),
    ("D40", "Khavedamsa (Maternal legacy)",   d40_khavedamsa),
    ("D45", "Akshavedamsa (Paternal legacy)", d45_akshavedamsa),
    ("D60", "Shashtiamsa (Past karma)",       d60_shashtiamsa),
]


def compute_all_vargas(planets: List[Dict], lagna_longitude: float) -> List[Dict]:
    """Build all divisional charts.

    Returns a list of dicts, one per varga, each containing the lagna sign
    in that varga, an array of 12 houses (whole-sign from varga lagna), and
    the planets placed in their varga signs / houses.
    """
    output = []
    for code, name, fn in VARGAS:
        v_lagna_sign = fn(lagna_longitude)
        houses = []
        for h in range(12):
            si = (v_lagna_sign + h) % 12
            houses.append({"house": h + 1, "sign": SIGNS[si], "sign_index": si, "planets": []})

        v_planets = []
        for p in planets:
            if p["name"] == "Lagna":
                continue
            v_si = fn(p["longitude"])
            v_house = ((v_si - v_lagna_sign) % 12) + 1
            entry = {
                "name": p["name"],
                "sign": SIGNS[v_si],
                "sign_index": v_si,
                "house": v_house,
                "retrograde": p.get("retrograde", False),
            }
            v_planets.append(entry)
            houses[v_house - 1]["planets"].append(p["name"] + ("(R)" if entry["retrograde"] else ""))

        # Mark lagna in house 1
        houses[0]["planets"].insert(0, "Lagna")

        output.append({
            "code": code,
            "name": name,
            "lagna_sign": SIGNS[v_lagna_sign],
            "lagna_sign_index": v_lagna_sign,
            "planets": v_planets,
            "houses": houses,
        })
    return output
