"""
Lightweight rule-based Vedic prediction generator.

These are *classical* Parashari indications based on:
  - Lagna (ascendant) sign
  - Moon sign (Rasi) and nakshatra
  - Sun sign
  - Planets in houses (basic karaka effects)
  - Yogas: Gajakesari, Chandra-Mangala, exaltation/debilitation
  - Current Vimshottari Mahadasha lord

This is a deterministic interpretation engine, not divination.
For a full reading, consult a qualified Jyotishi.
"""

from __future__ import annotations
from datetime import datetime
from typing import Dict, List

LAGNA_TRAITS = {
    "Aries":       "Bold, pioneering, energetic. Independent, competitive, sometimes impulsive. Mars-driven vitality.",
    "Taurus":      "Steady, sensual, patient. Values comfort, beauty, and security. Venus gives charm and persistence.",
    "Gemini":      "Curious, communicative, witty. Mercurial intelligence with a tendency to multitask.",
    "Cancer":      "Sensitive, nurturing, emotionally intuitive. Strong attachment to home and mother.",
    "Leo":         "Royal, magnanimous, expressive. Natural leader who needs recognition; warm-hearted.",
    "Virgo":       "Analytical, service-oriented, detail-focused. Refined intellect and discriminating mind.",
    "Libra":       "Diplomatic, refined, partnership-oriented. Strong sense of fairness and aesthetics.",
    "Scorpio":     "Intense, secretive, transformative. Deep emotions, occult interests, fierce loyalty.",
    "Sagittarius": "Philosophical, optimistic, dharmic. Loves teaching, travel, and higher knowledge.",
    "Capricorn":   "Disciplined, ambitious, pragmatic. Slow but enduring success through structure.",
    "Aquarius":    "Humanitarian, eccentric, visionary. Independent thinker drawn to groups and reform.",
    "Pisces":      "Imaginative, compassionate, mystical. Strong intuition; can be escapist if untrained.",
}

MOON_SIGN_TRAITS = {
    "Aries":       "emotionally direct, courageous, quick to act",
    "Taurus":      "emotionally stable and sensual; Moon is exalted here, granting steady mind",
    "Gemini":      "mentally restless, witty, fond of variety",
    "Cancer":      "deeply nurturing, intuitive, devoted to family — Moon is in own sign",
    "Leo":         "proud, generous-hearted, dignified",
    "Virgo":       "analytical, modest, sometimes anxious",
    "Libra":       "harmonious, refined, relationship-focused",
    "Scorpio":     "intense, secretive — Moon is debilitated; emotional turbulence possible",
    "Sagittarius": "optimistic, philosophical, freedom-loving",
    "Capricorn":   "reserved, ambitious, emotionally controlled",
    "Aquarius":    "detached, idealistic, unconventional",
    "Pisces":      "compassionate, dreamy, spiritually inclined",
}

SUN_SIGN_TRAITS = {
    "Aries":       "exalted Sun — strong vitality, leadership, command",
    "Taurus":      "diplomatic, artistic ego",
    "Gemini":      "intellectual self-expression",
    "Cancer":      "emotionally sensitive identity",
    "Leo":         "Sun in own sign — regal authority, integrity",
    "Virgo":       "service-oriented, detail-focused identity",
    "Libra":       "debilitated Sun — may struggle with self-assertion vs. partnership",
    "Scorpio":     "intense, willful, transformative identity",
    "Sagittarius": "principled, dharmic, teacher-like",
    "Capricorn":   "disciplined, status-driven",
    "Aquarius":    "reformer, group-oriented",
    "Pisces":      "spiritual, devotional identity",
}

HOUSE_KARAKA = {
    1: "self, body, vitality",
    2: "wealth, family, speech",
    3: "courage, siblings, communication",
    4: "mother, home, happiness, education",
    5: "intelligence, children, romance, mantras",
    6: "enemies, debts, disease, service",
    7: "spouse, partnerships, business",
    8: "longevity, transformation, occult, inheritance",
    9: "father, dharma, fortune, higher learning",
    10: "career, status, public action",
    11: "gains, friends, fulfilment of desires",
    12: "loss, expenses, foreign lands, moksha",
}

PLANET_IN_HOUSE = {
    "Sun":     "brings authority, recognition, but can scorch the matters of",
    "Moon":    "brings emotional sensitivity and public popularity to",
    "Mars":    "brings energy, courage, and conflict to",
    "Mercury": "brings intelligence, communication, and analytical skill to",
    "Jupiter": "brings wisdom, expansion, and good fortune to",
    "Venus":   "brings beauty, comfort, and relationships to",
    "Saturn":  "brings discipline, delays, and long-term results to",
    "Rahu":   "brings unconventional intensity and worldly desire to",
    "Ketu":   "brings detachment, spirituality, and sudden losses to",
}

DASHA_THEMES = {
    "Sun":     "authority, government, father, recognition; ego tests",
    "Moon":    "emotions, mother, home, public life; mind-related themes",
    "Mars":    "action, property, brothers, conflict, surgery; high energy",
    "Mercury": "communication, business, learning, travel, writing",
    "Jupiter": "wisdom, children, dharma, teaching, finance, marriage",
    "Venus":   "marriage, luxury, art, vehicles, pleasure",
    "Saturn":  "hard work, delay, structure, karma, longevity",
    "Rahu":   "ambition, foreign matters, technology, sudden rises and falls",
    "Ketu":   "spirituality, detachment, research, sudden endings",
}


def _planet(planets, name):
    return next((p for p in planets if p["name"] == name), None)


def generate_predictions(chart: Dict, current_dasha: Dict | None) -> List[str]:
    out: List[str] = []
    planets = chart["planets"]

    lagna_sign = chart["lagna"]["sign"]
    moon = _planet(planets, "Moon")
    sun = _planet(planets, "Sun")

    out.append(f"**Ascendant — {lagna_sign} Lagna:** {LAGNA_TRAITS.get(lagna_sign, '')}")
    if moon:
        out.append(
            f"**Moon in {moon['sign']} ({moon['nakshatra']} nakshatra, pada {moon['nakshatra_pada']}):** "
            f"You are {MOON_SIGN_TRAITS.get(moon['sign'], '')}. "
            f"Nakshatra lord is {moon['nakshatra_lord']}, which colours your inner emotional life."
        )
    if sun:
        out.append(f"**Sun in {sun['sign']} (House {sun['house']}):** {SUN_SIGN_TRAITS.get(sun['sign'], '')}.")

    # Dignity highlights
    for p in planets:
        if p["name"] == "Lagna":
            continue
        if p["dignity"] == "Exalted":
            out.append(f"**{p['name']} is Exalted in {p['sign']} (House {p['house']}):** "
                       f"strongly favourable for {HOUSE_KARAKA[p['house']]}.")
        elif p["dignity"] == "Debilitated":
            out.append(f"**{p['name']} is Debilitated in {p['sign']} (House {p['house']}):** "
                       f"weakness in matters of {HOUSE_KARAKA[p['house']]}; cancellation (Neecha-Bhanga) "
                       f"should be checked by a qualified astrologer.")
        elif p["dignity"] == "Own sign":
            out.append(f"**{p['name']} is in its own sign {p['sign']} (House {p['house']}):** "
                       f"healthy, stable indications for {HOUSE_KARAKA[p['house']]}.")

    # Generic placement comments for non-luminaries
    for name in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"):
        p = _planet(planets, name)
        if p:
            out.append(f"**{name} in House {p['house']} ({p['sign']}):** "
                       f"{PLANET_IN_HOUSE[name]} {HOUSE_KARAKA[p['house']]}.")

    # Yogas
    jup = _planet(planets, "Jupiter")
    if moon and jup:
        if jup["sign_index"] == moon["sign_index"] or \
           ((jup["sign_index"] - moon["sign_index"]) % 12) in (3, 6, 9):
            out.append("**Gaja-Kesari Yoga** (Jupiter in a Kendra from the Moon): "
                       "grants intelligence, fame, and good standing in society.")

    mars = _planet(planets, "Mars")
    if moon and mars and moon["sign_index"] == mars["sign_index"]:
        out.append("**Chandra-Mangala Yoga** (Moon conjunct Mars): "
                   "strong drive for wealth-creation; can give a fiery temperament.")

    # Dasha
    if current_dasha:
        out.append(f"**Current Mahadasha — {current_dasha['lord']}** "
                   f"(until {current_dasha['end'][:10]}): "
                   f"themes of {DASHA_THEMES.get(current_dasha['lord'], '')}.")

    out.append(
        "_Note: Predictions are generated from classical karaka and house "
        "significations. They are indicative, not deterministic. Sub-period "
        "(Antardasha) and transit (Gochara) analysis is recommended for timing._"
    )
    return out


def find_current_dasha(periods: List[Dict], now_utc: datetime) -> Dict | None:
    iso = now_utc.isoformat()
    for p in periods:
        if p["start"] <= iso <= p["end"]:
            return p
    return None
