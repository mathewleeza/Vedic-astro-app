"""
Synthesis layer: combined effects of all planetary positions in D1 and D9.

Where `detailed_analysis.py` describes each planet on its own, this module
weaves them together — conjunctions, mutual aspects, house clusters, planetary
war, the five Pancha-Mahapurusha yogas, Raja yogas (kendra-trikona lord
exchanges and conjunctions), Dhana yogas, Viparita Raja yogas, the Sun-Moon
relationship, and a D1-vs-D9 comparison that contrasts the outer life with
the inner soul-fruit.
"""

from __future__ import annotations
from typing import Dict, List, Optional, Tuple


SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]

SIGN_LORDS = [
    "Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury",
    "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter",
]

# Houses by category
KENDRA_HOUSES   = (1, 4, 7, 10)
TRIKONA_HOUSES  = (1, 5, 9)
DUSTHANA_HOUSES = (6, 8, 12)   # the trik-houses
UPACHAYA_HOUSES = (3, 6, 10, 11)

NATURAL_BENEFICS = ("Jupiter", "Venus", "Moon", "Mercury")
NATURAL_MALEFICS = ("Sun", "Mars", "Saturn", "Rahu", "Ketu")

# Functional benefic / malefic by Lagna (simplified Parashari classification)
# Yoga karakas (planets that own a kendra AND a trikona simultaneously)
YOGA_KARAKA = {
    "Cancer":    "Mars",     # owns 5 (Sc) and 10 (Ar)
    "Leo":       "Mars",     # owns 4 (Sc) and 9 (Ar)
    "Taurus":    "Saturn",   # owns 9 (Cap) and 10 (Aq)
    "Libra":     "Saturn",   # owns 4 (Cap) and 5 (Aq)
    "Aquarius":  "Venus",    # owns 4 (Ta) and 9 (Li)
    "Capricorn": "Venus",    # owns 5 (Ta) and 10 (Li)
}

# Special aspects (besides 7th, which all planets cast)
SPECIAL_ASPECTS = {
    "Mars":    (4, 8),       # 4th and 8th houses from itself
    "Jupiter": (5, 9),       # 5th and 9th
    "Saturn":  (3, 10),      # 3rd and 10th
    "Rahu":   (5, 7, 9),     # treated like Jupiter by many schools
    "Ketu":   (5, 7, 9),
}

# For Pancha-Mahapurusha yoga
MAHAPURUSHA = {
    "Mars":    ("Ruchaka",  "warrior-king qualities: courage, leadership, military or athletic excellence, sharp features and a commanding presence"),
    "Mercury": ("Bhadra",   "the gentle scholar: brilliant intellect, eloquence, success in writing/business, youthful good looks, longevity"),
    "Jupiter": ("Hamsa",    "the divine swan: noble character, wisdom, religious devotion, respect from elders, beautiful voice, dharma-aligned wealth"),
    "Venus":   ("Malavya",  "the lover-king: beauty, refinement, artistic genius, comfort, vehicles, devoted spouse, sensual happiness"),
    "Saturn":  ("Sasa",     "the rabbit-king: command over many, success through perseverance, leadership over workers, wealth from minerals/land, longevity"),
}


def _planet(planets, name) -> Optional[Dict]:
    return next((p for p in planets if p["name"] == name), None)


def _planets_in_house(planets, house) -> List[Dict]:
    return [p for p in planets if p.get("name") not in ("Lagna",) and p.get("house") == house]


def _planets_in_sign(planets, sign_index) -> List[Dict]:
    return [p for p in planets if p.get("name") not in ("Lagna",) and p.get("sign_index") == sign_index]


def _house_from(from_sign_idx: int, to_sign_idx: int) -> int:
    """Returns the house number (1..12) of `to_sign` counted from `from_sign`."""
    return ((to_sign_idx - from_sign_idx) % 12) + 1


def _sign_lord(sign_index: int) -> str:
    return SIGN_LORDS[sign_index]


def _house_lord(lagna_sign_idx: int, house_no: int) -> str:
    """Lord of the Nth house from the lagna."""
    return SIGN_LORDS[(lagna_sign_idx + house_no - 1) % 12]


def _aspects_to_house(planet: Dict, target_house: int) -> bool:
    """Does `planet` aspect `target_house`?  Uses Vedic full-aspect rules:
    every planet aspects the 7th from itself; Mars also 4 & 8; Jupiter also
    5 & 9; Saturn also 3 & 10."""
    diff = ((target_house - planet["house"]) % 12)
    if diff == 6:                                          # 7th aspect (diff = 6 means 7th house)
        return True
    if planet["name"] in SPECIAL_ASPECTS:
        for asp in SPECIAL_ASPECTS[planet["name"]]:
            if diff == (asp - 1):
                return True
    return False


# ===========================================================================
# A) D1 conjunctions and house clusters
# ===========================================================================

def _conjunctions(planets) -> List[Tuple[str, List[str]]]:
    """Return list of (sign, [planet names]) for every conjunction (>=2 planets)."""
    by_sign: Dict[int, List[str]] = {}
    for p in planets:
        if p["name"] == "Lagna":
            continue
        by_sign.setdefault(p["sign_index"], []).append(p["name"])
    return [(SIGNS[s], names) for s, names in by_sign.items() if len(names) >= 2]


CONJUNCTION_NARRATIVES = {
    frozenset(["Sun", "Moon"]): "**Sun + Moon (Amavasya yoga):** Born near the new moon. Powerful inner conflict between father and mother principles, ego and emotion. The personality fuses outer authority with private sensitivity; meditation, fasting and disciplined inner work are very fruitful.",
    frozenset(["Sun", "Mercury"]): "**Sun + Mercury (Budha-Aditya):** Brilliant intellect, eloquence, administrative skill — provided Mercury is more than ~14° from the Sun (otherwise combust). Excellent for writing, public speaking, government service.",
    frozenset(["Sun", "Venus"]): "**Sun + Venus:** Refined ego, artistic taste, charm in authority. Can give some friction in marriage as the spouse-significator is overshadowed by ego. Excellent for performing artists.",
    frozenset(["Sun", "Mars"]): "**Sun + Mars:** Fiery, commanding, surgically decisive temperament. Can be combative or harsh; gives great success in leadership, military, surgery, athletics. Beware of pride and aggression.",
    frozenset(["Sun", "Jupiter"]): "**Sun + Jupiter:** Dharmic authority, wise leader, philosophical king. Excellent for teaching, judicial work, government with integrity. Father may be a guru-figure.",
    frozenset(["Sun", "Saturn"]): "**Sun + Saturn:** Difficult father-pattern: authority is felt as burdensome, or one becomes an authority through long, lonely effort. Strong sense of duty; excellent for institutional leadership later in life.",
    frozenset(["Sun", "Rahu"]): "**Sun + Rahu (Grahana yoga, solar eclipse):** Ego eclipsed by ambition. Sudden rises and falls, unconventional power, possible father-related distance. Great worldly drive but spiritual humility is the cure.",
    frozenset(["Sun", "Ketu"]): "**Sun + Ketu (solar eclipse):** Self-doubt or detachment from worldly authority; turns the soul toward spirituality, research, mysticism. Father may be distant or saintly.",
    frozenset(["Moon", "Mars"]): "**Moon + Mars (Chandra-Mangala):** Powerful wealth-yoga; sharp emotional drive; entrepreneurial instinct. Can give a hot temper or conflict with mother/women. Excellent for commerce, real estate, surgery.",
    frozenset(["Moon", "Mercury"]): "**Moon + Mercury:** Quick, articulate, witty mind; talented in writing and speech; flexible emotions. Communication is your superpower.",
    frozenset(["Moon", "Jupiter"]): "**Moon + Jupiter (Gaja-Kesari when in kendras):** Wisdom united with feeling — kind, devotional, well-loved, generous, intuitive. One of the sweetest combinations possible.",
    frozenset(["Moon", "Venus"]): "**Moon + Venus:** Romantic, artistic, deeply attractive; love of music, beauty, and devotion. Sweet emotional life and a magnetic charm.",
    frozenset(["Moon", "Saturn"]): "**Moon + Saturn (Vish/Punarphoo yoga):** Heavy heart, melancholic moods, distance from mother, hard-won emotional maturity. Great spiritual depth emerges through suffering. Worship of Shiva is classically advised.",
    frozenset(["Moon", "Rahu"]): "**Moon + Rahu (Grahana, lunar eclipse):** Restless mind, anxiety, unusual emotional patterns, foreign attractions, possible psychic or addictive tendencies. Meditation and grounding are essential.",
    frozenset(["Moon", "Ketu"]): "**Moon + Ketu (lunar eclipse):** Mystical, withdrawn, intuitive emotional life; emotional disconnection from mother possible; deep spiritual leanings.",
    frozenset(["Mars", "Mercury"]): "**Mars + Mercury:** Sharp, strategic, debating intelligence; engineer's mind; excellent for surgery, technology, sales. Speech can be cutting.",
    frozenset(["Mars", "Jupiter"]): "**Mars + Jupiter (Guru-Mangala):** Dharmic warrior — courage with principle. Excellent for law enforcement, righteous leadership, athletic-spiritual paths like yoga. High moral courage.",
    frozenset(["Mars", "Venus"]): "**Mars + Venus:** Intense passion, magnetic sexuality, artistic-athletic blend; can give multiple romantic involvements or strong attractions. Great for the arts and for partnership-driven action.",
    frozenset(["Mars", "Saturn"]): "**Mars + Saturn:** Disciplined power but with friction — accident-prone or surgical, capable of enormous sustained effort, sometimes prone to harshness. Engineering, mining, military, asceticism suit.",
    frozenset(["Mars", "Rahu"]): "**Mars + Rahu (Angarak):** Explosive, unconventional, fearless, sometimes reckless; great drive but accident-/violence-prone if afflicted. Channel into research, sports, surgery, technology.",
    frozenset(["Mars", "Ketu"]): "**Mars + Ketu:** Fierce, mystical warrior; martial-spiritual gifts; possible accidents or surgeries; great for occult, kundalini, weapons-related work.",
    frozenset(["Mercury", "Jupiter"]): "**Mercury + Jupiter:** Wisdom + intellect — the scholar's combination. Excellent for teaching, writing, finance, philosophy, law. Honest and articulate.",
    frozenset(["Mercury", "Venus"]): "**Mercury + Venus:** Charming, witty, artistic communicator; success in design, media, fashion, hospitality, diplomacy. Pleasant speech and a refined intellect.",
    frozenset(["Mercury", "Saturn"]): "**Mercury + Saturn:** Disciplined intelligence; mature analytical power; excellent for research, planning, accounting, long writing projects. Slow-speaking but precise.",
    frozenset(["Mercury", "Rahu"]): "**Mercury + Rahu:** Unconventional, sharp, sometimes deceptive intellect; brilliant in tech, computing, foreign business, marketing. Can twist words.",
    frozenset(["Mercury", "Ketu"]): "**Mercury + Ketu:** Mystical or mathematical mind; gifted in research, occult, code-breaking, languages of the past; can be socially awkward.",
    frozenset(["Jupiter", "Venus"]): "**Jupiter + Venus:** The two great benefics together — graceful, prosperous, devotional life. Excellent for teaching, finance, art, marriage. Great wealth yoga.",
    frozenset(["Jupiter", "Saturn"]): "**Jupiter + Saturn (Brahma yoga):** Mature wisdom + discipline. Slow-burn success, often as a respected institution-builder, judge, or elder. Conservative wealth.",
    frozenset(["Jupiter", "Rahu"]): "**Jupiter + Rahu (Guru-Chandala):** Unconventional wisdom — brilliant or dharmically confused; foreign teachers; can give an unorthodox guru figure. The work is to keep wisdom pure.",
    frozenset(["Jupiter", "Ketu"]): "**Jupiter + Ketu:** Spiritual liberation yoga — the soul wants moksha, not worldly fruit. Deep meditation, scriptural study, possible monastic leanings.",
    frozenset(["Venus", "Saturn"]): "**Venus + Saturn:** Mature love — late marriage, often older or serious spouse, but enduring. Disciplined art; success in design with restraint, or in industries connecting beauty + structure.",
    frozenset(["Venus", "Rahu"]): "**Venus + Rahu:** Unconventional desires; foreign romance; intense magnetism; great for entertainment, fashion, foreign luxuries — but indulgence must be watched.",
    frozenset(["Venus", "Ketu"]): "**Venus + Ketu:** Spiritual love or detachment in marriage; devotional artist; the lover renounces, or finds the divine in the beloved.",
    frozenset(["Saturn", "Rahu"]): "**Saturn + Rahu:** Heavy karmic placement — slow grinding ambition, fear, isolation, but extraordinary endurance. Strong in research, foreign service, deep transformation.",
    frozenset(["Saturn", "Ketu"]): "**Saturn + Ketu:** Renunciation through duty; ascetic streak; possible chronic but spiritualizing health themes; deep meditative capacity.",
    frozenset(["Rahu", "Ketu"]): "**Rahu + Ketu:** Impossible combination in the same sign (they are always 180° apart) — this should never appear. If it does, treat as a chart-data error.",
}


def _conjunction_text(names: List[str]) -> str:
    if len(names) == 2:
        key = frozenset(names)
        return CONJUNCTION_NARRATIVES.get(key, f"**{' + '.join(names)}:** combined energies of these planets blend in this sign.")
    # 3+ planets: stellium
    return (f"**Stellium ({' + '.join(names)}):** a powerful concentration of energies in one sign. "
            f"This area of life dominates the chart — one's identity, effort and destiny pour disproportionately into the affairs of "
            f"this sign and house. Great force, but limited diversification.")


# ===========================================================================
# B) Major yogas (raja, dhana, viparita, mahapurusha, neecha-bhanga)
# ===========================================================================

def _detect_mahapurusha(planets, lagna_sign_idx) -> List[str]:
    """Pancha-Mahapurusha yogas: Mars/Mercury/Jupiter/Venus/Saturn in own/exalted
    sign AND in a kendra from the lagna."""
    out = []
    for p in planets:
        if p["name"] not in MAHAPURUSHA:
            continue
        dignity = p.get("dignity") or _quick_dignity(p["name"], p["sign_index"])
        if dignity not in ("Exalted", "Own sign"):
            continue
        house = ((p["sign_index"] - lagna_sign_idx) % 12) + 1
        if house not in KENDRA_HOUSES:
            continue
        yoga_name, desc = MAHAPURUSHA[p["name"]]
        out.append(
            f"**{yoga_name} Yoga** — {p['name']} {dignity.lower()} in {p['sign']} "
            f"(House {house}, a kendra). This is one of the **Pancha-Mahapurusha** "
            f"(five great-person) yogas: it grants {desc}. Considered a chart-defining strength."
        )
    return out


def _detect_neecha_bhanga(planets, lagna_sign_idx) -> List[str]:
    """Simplified Neecha-Bhanga checks — the cancellation of debilitation."""
    NEECHA_LORD = {
        "Sun": "Saturn", "Moon": "Mars", "Mars": "Moon", "Mercury": "Jupiter",
        "Jupiter": "Mars", "Venus": "Mercury", "Saturn": "Sun",
    }
    EXALT_LORD = {
        "Sun": "Sun", "Moon": "Venus", "Mars": "Saturn", "Mercury": "Mercury",
        "Jupiter": "Moon", "Venus": "Jupiter", "Saturn": "Venus",
    }
    out = []
    for p in planets:
        dignity = p.get("dignity") or _quick_dignity(p["name"], p["sign_index"])
        if dignity != "Debilitated" or p["name"] not in NEECHA_LORD:
            continue
        # Rule 1: lord of the debilitation sign is in a kendra from lagna
        deb_sign_lord = SIGN_LORDS[p["sign_index"]]
        deb_lord_p = _planet(planets, deb_sign_lord)
        rule1 = deb_lord_p and (((deb_lord_p["sign_index"] - lagna_sign_idx) % 12) + 1) in KENDRA_HOUSES
        # Rule 2: planet that would be exalted in this sign is also in kendra from lagna
        exalt_p_name = NEECHA_LORD[p["name"]]  # planet exalted in same sign — wait, this is wrong; this is the planet whose own sign is the debility
        rule2_p = _planet(planets, EXALT_LORD[p["name"]])
        rule2 = rule2_p and (((rule2_p["sign_index"] - lagna_sign_idx) % 12) + 1) in KENDRA_HOUSES
        if rule1 or rule2:
            out.append(
                f"**Neecha-Bhanga Raja Yoga** — {p['name']}'s debilitation in {p['sign']} is **cancelled** "
                f"({'lord of the sign in a kendra' if rule1 else 'compensating exaltation lord in a kendra'}). "
                f"Such cancellation often turns a planetary weakness into a great later-life strength: a king "
                f"who rises from poverty, a leader who emerges from early failure."
            )
    return out


def _detect_raja_yogas(planets, lagna_sign_idx) -> List[str]:
    """Raja yogas: conjunctions or mutual aspects between lords of kendras and trikonas."""
    out = []
    kendra_lords = set()
    trikona_lords = set()
    for h in KENDRA_HOUSES:
        kendra_lords.add(_house_lord(lagna_sign_idx, h))
    for h in TRIKONA_HOUSES:
        trikona_lords.add(_house_lord(lagna_sign_idx, h))

    pairs_seen = set()
    for k in kendra_lords:
        for t in trikona_lords:
            if k == t or (k, t) in pairs_seen or (t, k) in pairs_seen:
                continue
            pairs_seen.add((k, t))
            kp = _planet(planets, k)
            tp = _planet(planets, t)
            if not kp or not tp:
                continue
            # Conjunction
            if kp["sign_index"] == tp["sign_index"]:
                out.append(f"**Raja Yoga** — {k} (kendra lord) and {t} (trikona lord) conjoined in {kp['sign']}. "
                           f"This classical combination grants authority, status, and elevation in life — the central "
                           f"yoga of worldly success in Parashari astrology.")
            # Mutual aspect (simplified: in mutual 7th)
            elif _aspects_to_house(kp, tp["house"]) and _aspects_to_house(tp, kp["house"]):
                out.append(f"**Raja Yoga (mutual aspect)** — {k} (kendra lord) and {t} (trikona lord) aspect each other. "
                           f"A milder but still strong combination for status and recognition.")
    return out


def _detect_dhana_yogas(planets, lagna_sign_idx) -> List[str]:
    """Dhana yogas: connections between lords of 1, 2, 5, 9, 11 (the wealth-houses)."""
    wealth_houses = (1, 2, 5, 9, 11)
    lords = {h: _house_lord(lagna_sign_idx, h) for h in wealth_houses}
    out = []
    pairs = []
    keys = list(lords.keys())
    for i in range(len(keys)):
        for j in range(i+1, len(keys)):
            a, b = keys[i], keys[j]
            la, lb = lords[a], lords[b]
            if la == lb:
                continue
            pa, pb = _planet(planets, la), _planet(planets, lb)
            if not pa or not pb:
                continue
            if pa["sign_index"] == pb["sign_index"]:
                pairs.append(f"the {a}H lord {la} and {b}H lord {lb} conjoined in {pa['sign']}")
    if pairs:
        out.append("**Dhana Yoga** — wealth-yoga combinations detected: " + "; ".join(pairs) +
                   ". These classical combinations indicate the **flow and accumulation of wealth** during the dashas of these planets.")
    return out


def _detect_viparita_raja_yogas(planets, lagna_sign_idx) -> List[str]:
    """Viparita Raja Yoga: dusthana lords (6,8,12) sitting in another dusthana."""
    out = []
    for h in DUSTHANA_HOUSES:
        lord = _house_lord(lagna_sign_idx, h)
        lp = _planet(planets, lord)
        if not lp:
            continue
        lord_house = lp["house"]
        if lord_house in DUSTHANA_HOUSES and lord_house != h:
            out.append(
                f"**Viparita Raja Yoga** — the {h}H lord {lord} sits in the {lord_house}H "
                f"(another dusthana). Classical texts call this the 'reverse king-maker': "
                f"adversity, illness, debt, or loss become *the very source* of one's later "
                f"rise. Setbacks are not what they seem."
            )
    return out


def _detect_yoga_karaka(planets, lagna_sign) -> List[str]:
    if lagna_sign not in YOGA_KARAKA:
        return []
    yk = YOGA_KARAKA[lagna_sign]
    p = _planet(planets, yk)
    if not p:
        return []
    dignity = p.get("dignity") or _quick_dignity(p["name"], p["sign_index"])
    return [
        f"**Yoga-Karaka {yk}** — for **{lagna_sign} Lagna**, {yk} is the unique planet "
        f"that simultaneously rules a kendra and a trikona, making it the most important "
        f"planet for status, success, and overall flourishing in this chart. "
        f"{yk} sits in **{p['sign']}, House {p['house']}** "
        f"({'in a powerful position' if dignity in ('Exalted','Own sign') else 'in average dignity' if dignity=='—' else 'in challenging dignity'}). "
        f"The dasha of {yk} is one of the most important periods of your life."
    ]


def _detect_kemadruma(planets, lagna_sign_idx) -> List[str]:
    """Kemadruma — Moon with no planets in adjacent or same sign (excluding Sun/nodes/Lagna)."""
    moon = _planet(planets, "Moon")
    if not moon:
        return []
    prev_s = (moon["sign_index"] - 1) % 12
    next_s = (moon["sign_index"] + 1) % 12
    same_s = moon["sign_index"]
    company = [p for p in planets
               if p["name"] not in ("Moon", "Lagna", "Rahu", "Ketu")
               and p["sign_index"] in (prev_s, next_s, same_s)
               and not (p["name"] == "Sun" and p["sign_index"] == same_s)]
    if not company:
        return ["**Kemadruma Yoga** — the Moon is isolated (no planet in the same or adjacent signs apart from Sun/nodes). "
                "Classical effect: periods of emotional loneliness or financial unevenness — *but* this yoga is easily "
                "cancelled by other factors (Moon in a kendra, aspect of benefics, etc.). Have a Jyotishi check for cancellation."]
    return []


# ===========================================================================
# C) Sun-Moon dynamic, lagna-lord story, malefic load
# ===========================================================================

def _sun_moon_paragraph(planets) -> str:
    sun = _planet(planets, "Sun")
    moon = _planet(planets, "Moon")
    if not sun or not moon:
        return ""
    diff = (moon["sign_index"] - sun["sign_index"]) % 12
    if diff == 0:
        phase = "**Amavasya (new moon birth)** — Sun and Moon in the same sign. The conscious self and the emotional self are tightly fused; great inner depth and need for solitary reflection. Mind can be intense or self-questioning. Spiritual practice and journaling are highly fruitful."
    elif diff == 6:
        phase = "**Purnima (full moon birth)** — Sun and Moon opposed. Strong polarisation between the public self and the private feeling-life; relationships mirror back inner conflicts. The personality is luminous and others see it clearly. Awareness of opposites is a lifelong theme."
    elif 1 <= diff <= 5:
        phase = "**Waxing Moon (Shukla Paksha)** — Moon ahead of the Sun; mind is growing, optimistic, outward-flowing. Generally considered an auspicious lunar phase for energy and recovery."
    else:  # 7..11
        phase = "**Waning Moon (Krishna Paksha)** — Moon behind the Sun; mind is reflective, inward, contemplative. Said to give a more karma-resolving, introspective temperament. Excellent for spiritual study."
    same = "Both luminaries occupy the **same house**, doubling its importance in life." if sun["house"] == moon["house"] else \
           f"Sun in House {sun['house']}, Moon in House {moon['house']} — outer purpose ({sun['house']}H themes) and inner emotional life ({moon['house']}H themes) work along different axes."
    return f"{phase} {same}"


def _malefic_load(planets, lagna_sign_idx) -> str:
    """Count strong malefic placements in 1H, 2H, 7H (sensitive houses)."""
    issues = []
    # Mangal Dosha quick check
    mars = _planet(planets, "Mars")
    if mars and mars["house"] in (1, 2, 4, 7, 8, 12):
        issues.append(
            f"**Mangal Dosha (Kuja Dosha)** — Mars sits in the {mars['house']}H, one of the houses "
            f"where it is classically said to disturb marital harmony. Cancellation factors exist (Mars "
            f"in own/exalted sign, aspect of Jupiter, marriage to another Manglik partner, etc.) and "
            f"should be checked before drawing conclusions. The doshic effect typically softens after "
            f"age 28."
        )
    # Kala Sarpa check
    rahu = _planet(planets, "Rahu")
    ketu = _planet(planets, "Ketu")
    if rahu and ketu:
        rahu_lon = rahu["longitude"]
        ketu_lon = ketu["longitude"]
        # Check if all 7 grahas fall on one side of Rahu-Ketu axis
        def _in_arc(lon_start, lon_end, p_lon):
            # arc going from start to end the short way around the circle
            # Here we want all planets within the 180° arc from Rahu to Ketu (one direction)
            arc = (lon_end - lon_start) % 360
            x = (p_lon - lon_start) % 360
            return 0 <= x <= arc
        names = ("Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn")
        ps = [_planet(planets, n) for n in names]
        ps = [p for p in ps if p]
        if len(ps) == 7:
            arc_a = all(_in_arc(rahu_lon, ketu_lon, p["longitude"]) for p in ps)
            arc_b = all(_in_arc(ketu_lon, rahu_lon, p["longitude"]) for p in ps)
            if arc_a or arc_b:
                issues.append(
                    "**Kala Sarpa Yoga** — all seven traditional planets fall on one side of the "
                    "Rahu-Ketu axis. Said to give intense karmic patterns, periods of obstruction "
                    "followed by sudden breakthroughs, and a destiny that bends sharply at certain "
                    "ages. Modern astrologers debate its severity; many strong charts have it. "
                    "Worship of the nagas (serpents) and Shiva is the classical remedy."
                )
    return "\n".join(issues)


# ===========================================================================
# D) D1 SYNTHESIS BUILDER
# ===========================================================================

def synthesize_d1(chart: Dict, gender: str = "unspecified") -> Dict:
    planets = chart["planets"]
    lagna_sign = chart["lagna"]["sign"]
    lagna_sign_idx = chart["lagna"]["sign_index"]

    sections: List[Dict] = []

    # 1. Conjunctions (the most important "combined effect")
    conj = _conjunctions(planets)
    if conj:
        paras = ["When two or more planets sit in the same sign, their energies fuse — "
                 "creating a single blended influence that often dominates the chart's psychology."]
        for sign, names in conj:
            paras.append(f"*In {sign}:* " + _conjunction_text(names))
        sections.append({
            "title": "Planetary Fusions (Conjunctions)",
            "subtitle": f"{len(conj)} conjunction{'s' if len(conj)>1 else ''} found",
            "paragraphs": paras,
        })
    else:
        sections.append({
            "title": "Planetary Fusions (Conjunctions)",
            "subtitle": "No conjunctions",
            "paragraphs": ["No two grahas share a sign. Each planet expresses its energy independently — "
                           "the personality is more diversified and balanced, but no single area of life "
                           "receives an overwhelming concentration of force."],
        })

    # 2. House clusters (which houses get the most planetary attention?)
    house_count = {}
    for p in planets:
        if p["name"] == "Lagna":
            continue
        house_count[p["house"]] = house_count.get(p["house"], 0) + 1
    busy = sorted(house_count.items(), key=lambda x: -x[1])
    busy = [b for b in busy if b[1] >= 2]
    if busy:
        from .detailed_analysis import HOUSE_DEEP
        cluster_paras = ["Where many planets gather, life-force concentrates. The busiest houses in "
                         "your chart show the *fields* in which your destiny most intensely plays out."]
        for h, n in busy[:3]:
            h_name, h_themes = HOUSE_DEEP[h]
            ps_in = _planets_in_house(planets, h)
            names = ", ".join(p["name"] for p in ps_in)
            cluster_paras.append(
                f"**House {h} ({h_name}) — {n} planets ({names}):** an unusually large share of "
                f"your karmic attention falls on the matters of this house: {h_themes}. "
                f"Major life events, decisions, and identity-themes will arise here."
            )
        sections.append({
            "title": "House Clusters — Where Life Concentrates",
            "subtitle": "Houses with multiple planets",
            "paragraphs": cluster_paras,
        })

    # 3. Mahapurusha + Yoga-karaka + Raja yogas + Dhana yogas + Viparita + Neecha-bhanga
    yoga_paras = []
    yoga_paras += _detect_mahapurusha(planets, lagna_sign_idx)
    yoga_paras += _detect_yoga_karaka(planets, lagna_sign)
    yoga_paras += _detect_raja_yogas(planets, lagna_sign_idx)
    yoga_paras += _detect_dhana_yogas(planets, lagna_sign_idx)
    yoga_paras += _detect_viparita_raja_yogas(planets, lagna_sign_idx)
    yoga_paras += _detect_neecha_bhanga(planets, lagna_sign_idx)
    yoga_paras += _detect_kemadruma(planets, lagna_sign_idx)
    if yoga_paras:
        sections.append({
            "title": "Major Combined Yogas",
            "subtitle": "Pancha-Mahapurusha · Yoga-Karaka · Raja · Dhana · Viparita · Neecha-Bhanga",
            "paragraphs": yoga_paras,
        })

    # 4. Sun-Moon synthesis
    sm = _sun_moon_paragraph(planets)
    if sm:
        sections.append({
            "title": "Sun & Moon — Outer Self meets Inner Self",
            "subtitle": "The luminaries' relationship",
            "paragraphs": [sm],
        })

    # 5. Lagna-lord journey: where does the chart "live"?
    asc_lord_name = _sign_lord(lagna_sign_idx)
    ll = _planet(planets, asc_lord_name)
    if ll:
        from .detailed_analysis import HOUSE_DEEP
        h_name, h_themes = HOUSE_DEEP[ll["house"]]
        # Who else sits with the lagna lord?
        roommates = [p["name"] for p in _planets_in_sign(planets, ll["sign_index"]) if p["name"] != asc_lord_name]
        rmate = (f" Together with {', '.join(roommates)}, " 
                 f"these energies blend with the personality lord.") if roommates else ""
        # Who aspects the lagna?
        aspectors = [p["name"] for p in planets if p["name"] not in ("Lagna",) and _aspects_to_house(p, 1)]
        asp_text = (f" The Lagna itself is aspected by **{', '.join(aspectors)}** — "
                    f"these planets directly shape your appearance, vitality and sense of self.") if aspectors else ""
        sections.append({
            "title": "The Story of the Personality (Lagna-Lord Journey)",
            "subtitle": f"{asc_lord_name} from Lagna → House {ll['house']}",
            "paragraphs": [
                f"Your personality lord **{asc_lord_name}** travels from the 1st house "
                f"(your self) into **House {ll['house']} ({h_name})** in the sign of "
                f"**{ll['sign']}**. Read this as a sentence: *'My self is most invested in "
                f"{h_themes}.'* This is the central direction of your life-energy.{rmate}{asp_text}"
            ],
        })

    # 6. Malefic load & doshas
    ml = _malefic_load(planets, lagna_sign_idx)
    if ml:
        sections.append({
            "title": "Doshas to be Aware Of",
            "subtitle": "Mangal Dosha · Kala Sarpa · other classical warnings",
            "paragraphs": [ml],
        })

    # 7. Overall life narrative — synthesis of everything
    summary = _overall_d1_summary(chart, sections)
    sections.insert(0, {
        "title": "The Chart in One Reading",
        "subtitle": "Synthesis of all planetary positions",
        "paragraphs": [summary],
    })

    # 8. Closing narrative — weaves all the detected effects into one prose reading
    closing = _closing_narrative_d1(chart, sections)
    sections.append({
        "title": "Closing Narrative — Your Life in Prose",
        "subtitle": "All the synthesized effects, woven into a single story",
        "paragraphs": closing,
    })

    # 9. Plain-language closing — same format as the other vargas
    from .varga_insights import insight_d1
    sections.append({
        "title": "What this Means for You — In Plain Language",
        "subtitle": "Concrete predictions about your overall life",
        "paragraphs": insight_d1(chart) + [
            "_These are tendencies, not fates — strong indications you can work with, soften, or amplify through your own choices and (where suggested) classical remedies._"
        ],
    })

    return {"chart": "D1 — Combined Synthesis", "sections": sections}


def _overall_d1_summary(chart, prior_sections) -> str:
    planets = chart["planets"]
    lagna_sign = chart["lagna"]["sign"]
    moon = _planet(planets, "Moon")
    sun = _planet(planets, "Sun")
    asc_lord = SIGN_LORDS[chart["lagna"]["sign_index"]]
    ll = _planet(planets, asc_lord)

    # Count how many planets are exalted/debilitated/own-sign
    strong = sum(1 for p in planets if p["dignity"] in ("Exalted", "Own sign"))
    weak = sum(1 for p in planets if p["dignity"] == "Debilitated")
    n_yogas = sum(len(s["paragraphs"]) for s in prior_sections if "Yoga" in s["title"])

    return (
        f"Your chart rises in **{lagna_sign}**, giving you the "
        f"outer expression of that sign. The personality-lord {asc_lord} sits in "
        f"**House {ll['house']} ({ll['sign']})**, telling us that the central effort "
        f"of your life is invested in those affairs. "
        f"Your Sun (soul) is in **{sun['sign']} (House {sun['house']})** and your Moon "
        f"(mind) in **{moon['sign']} (House {moon['house']}, {moon['nakshatra']} nakshatra)** "
        f"— so consciously you carry the qualities of {sun['sign']}, while emotionally "
        f"and instinctively you live as a {moon['sign']} person. "
        f"You have **{strong}** planet(s) in exaltation or own-sign (strong promise) and "
        f"**{weak}** in debilitation (areas needing care or remedy). "
        f"Of the classical combined-effect yogas, this chart shows roughly "
        f"**{n_yogas}** identifiable indications. Read together, the chart points to a "
        f"life whose central themes are written by the placements of {asc_lord}, "
        f"the Moon, and the busiest houses — these are the levers of your destiny."
    )


# ===========================================================================
# E) D9 SYNTHESIS BUILDER + D1/D9 COMPARISON
# ===========================================================================

def synthesize_d9(d9_chart: Dict, d1_chart: Dict, gender: str = "unspecified") -> Dict:
    """
    d9_chart  – the entry from compute_all_vargas() with code=='D9'
                (contains planets with sign/house in the Navamsa, lagna_sign etc.)
    d1_chart  – the full D1 chart dict
    gender    – 'female' | 'male' | 'unspecified'
    """
    sections: List[Dict] = []
    d9_planets = d9_chart["planets"]
    d9_lagna_sign = d9_chart["lagna_sign"]
    d9_lagna_sign_idx = d9_chart["lagna_sign_index"]

    # 1. Conjunctions inside the Navamsa
    by_sign: Dict[int, List[str]] = {}
    for p in d9_planets:
        by_sign.setdefault(p["sign_index"], []).append(p["name"])
    conj = [(SIGNS[s], names) for s, names in by_sign.items() if len(names) >= 2]
    if conj:
        paras = ["In the Navamsa, conjunctions reveal which planetary energies fuse on the "
                 "**inner / soul / marital** level — sometimes very different from D1."]
        for sign, names in conj:
            paras.append(f"*In {sign} (D9):* " + _conjunction_text(names))
        sections.append({
            "title": "Navamsa Conjunctions",
            "subtitle": f"{len(conj)} fusion{'s' if len(conj)>1 else ''} on the soul-level",
            "paragraphs": paras,
        })

    # 2. Vargottama survey (already shown elsewhere, but we synthesize meaning)
    d1_planets = d1_chart["planets"]
    vgs = []
    for d1p in d1_planets:
        if d1p["name"] == "Lagna":
            continue
        d9p = next((x for x in d9_planets if x["name"] == d1p["name"]), None)
        if d9p and d9p["sign"] == d1p["sign"]:
            vgs.append(d1p["name"])
    if vgs:
        sections.append({
            "title": "Doubled Strength — Vargottama Across D1 & D9",
            "subtitle": ", ".join(vgs),
            "paragraphs": [
                f"The planet(s) **{', '.join(vgs)}** occupy the same sign in both your D1 and D9. "
                f"This is called *Vargottama* — 'best of the divisions'. Such planets deliver "
                f"their promise with unusual clarity and force; what they signify in the D1 "
                f"will actually manifest in life, not just remain a potential. They are the "
                f"**most reliable engines** of your destiny."
            ],
        })

    # 3. Promotions and demotions: planets that strengthen or weaken from D1 → D9
    promoted = []
    demoted = []
    for d1p in d1_planets:
        if d1p["name"] == "Lagna":
            continue
        d9p = next((x for x in d9_planets if x["name"] == d1p["name"]), None)
        if not d9p:
            continue
        # Compute D9 dignity
        d9_dignity = _quick_dignity(d1p["name"], d9p["sign_index"])
        # Compare
        if d1p["dignity"] in ("Debilitated", "—") and d9_dignity in ("Exalted", "Own sign"):
            promoted.append((d1p["name"], d1p["dignity"], d9p["sign"], d9_dignity))
        elif d1p["dignity"] in ("Exalted", "Own sign") and d9_dignity == "Debilitated":
            demoted.append((d1p["name"], d1p["sign"], d9p["sign"]))
    if promoted or demoted:
        paras = ["Comparing dignity in the D1 (worldly promise) with dignity in the D9 (actual fruit) "
                 "shows which planets *grow* and which *shrink* as life matures."]
        for name, d1d, d9sign, d9d in promoted:
            paras.append(
                f"**{name} promoted:** {d1d.lower() if d1d != '—' else 'neutral'} in the D1 → "
                f"**{d9d}** in {d9sign} in the D9. The planet's affairs **improve** with maturity; "
                f"early-life weaknesses convert into later strengths. A genuinely hopeful indication."
            )
        for name, d1sign, d9sign in demoted:
            paras.append(
                f"**{name} demoted:** strong in {d1sign} in the D1 → debilitated in {d9sign} in the D9. "
                f"The early-life promise of this planet may not fully ripen; classical remedies "
                f"(mantras, charity associated with the planet) are recommended to preserve the gift."
            )
        sections.append({
            "title": "Promotions & Demotions — D1 → D9",
            "subtitle": "Where planetary promise grows or shrinks in maturity",
            "paragraphs": paras,
        })

    # 4. The 7th-house spouse picture, synthesized
    spouse_word = {"female": "husband", "male": "wife"}.get(gender, "spouse")
    seventh_planets = [p for p in d9_planets if p["house"] == 7]
    seventh_sign_idx = (d9_lagna_sign_idx + 6) % 12
    seventh_lord_name = SIGN_LORDS[seventh_sign_idx]
    seventh_lord_d9 = next((p for p in d9_planets if p["name"] == seventh_lord_name), None)
    spouse_paras = [
        f"In the Navamsa, the **7th house = your {spouse_word}**. Yours is **{SIGNS[seventh_sign_idx]}**, "
        f"ruled by **{seventh_lord_name}**."
    ]
    if seventh_lord_d9:
        spouse_paras.append(
            f"The 7th lord {seventh_lord_name} is placed in **{seventh_lord_d9['sign']}** in the "
            f"Navamsa, **House {seventh_lord_d9['house']}**. This describes the **environment** "
            f"in which your {spouse_word} will be found and the *kind of life* the marriage will create."
        )
    if seventh_planets:
        names = ", ".join(p["name"] for p in seventh_planets)
        spouse_paras.append(f"Planets in your D9 7th house: **{names}** — these directly imprint themselves "
                            f"on your {spouse_word}'s character (see the per-planet effects in the dedicated D9 section above).")
    if not seventh_planets and seventh_lord_d9 and seventh_lord_d9["house"] in (6, 8, 12):
        spouse_paras.append("⚠️ The 7th lord sitting in a dusthana suggests **delays or obstacles in marriage**. "
                            "Worship of the 7th lord and recitation of the relevant mantra is the classical remedy.")
    sections.append({
        "title": f"{spouse_word.capitalize()} Synthesis",
        "subtitle": "Combined picture from sign + lord + occupants",
        "paragraphs": spouse_paras,
    })

    # 5. Major D9 yogas (re-using the same machinery)
    d9_yogas = []
    d9_yogas += _detect_mahapurusha(d9_planets, d9_lagna_sign_idx)
    d9_yogas += _detect_raja_yogas(d9_planets, d9_lagna_sign_idx)
    d9_yogas += _detect_yoga_karaka(d9_planets, d9_lagna_sign)
    if d9_yogas:
        sections.append({
            "title": "Yogas Active in the Navamsa",
            "subtitle": "The fruit-level combinations",
            "paragraphs": [
                "A yoga that exists in the **Navamsa** is said to actually deliver its promised "
                "effect, even if it is weak in the D1. Conversely, a strong D1 yoga without "
                "support in the D9 may remain only a potential. The following are detectable in your D9:"
            ] + d9_yogas,
        })

    # 6. D1 vs D9 character comparison
    d1_lagna = d1_chart["lagna"]["sign"]
    if d1_lagna != d9_lagna_sign:
        sections.append({
            "title": "D1 vs D9 — Outer Self vs Inner Self",
            "subtitle": f"D1 Lagna: {d1_lagna} · D9 Lagna: {d9_lagna_sign}",
            "paragraphs": [
                f"Your **outer personality** (D1 = {d1_lagna}) and your **inner soul-character** "
                f"(D9 = {d9_lagna_sign}) are *different signs*. People meet your {d1_lagna} face "
                f"first — the outer style — but the {d9_lagna_sign} self is the one that *governs "
                f"your maturity, your marriage, and your real motivations*. Often, the second half "
                f"of life expresses the D9 nature more openly than the first."
            ],
        })
    else:
        sections.append({
            "title": "D1 = D9 — Unified Self",
            "subtitle": f"Both lagnas are {d1_lagna}",
            "paragraphs": [
                f"Both your D1 and D9 ascendants are **{d1_lagna}** — your outer personality and inner "
                f"soul-character speak the same language. There is unusual coherence and integrity to your "
                f"nature; what people see is what is really there. Vargottama Lagna is considered a strong "
                f"indication of an authentic, unified life."
            ],
        })

    # 7. Closing narrative for D9
    closing = _closing_narrative_d9(d9_chart, d1_chart, sections)
    sections.append({
        "title": "Closing Narrative — The Inner Story in Prose",
        "subtitle": "Marriage, dharma, and the soul's fruit, woven together",
        "paragraphs": closing,
    })

    # 8. Plain-language closing — same format as the other vargas
    from .varga_insights import insight_d9_plain
    sections.append({
        "title": "What this Means for You — In Plain Language",
        "subtitle": "Concrete predictions about marriage, inner self, and dharma",
        "paragraphs": insight_d9_plain(d9_chart, d1_chart, gender=gender) + [
            "_These are tendencies, not fates — strong indications you can work with, soften, or amplify through your own choices and (where suggested) classical remedies._"
        ],
    })

    return {"chart": "D9 — Combined Synthesis", "sections": sections}


def _quick_dignity(planet: str, sign_index: int) -> str:
    EXALT = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3,
             "Venus": 11, "Saturn": 6, "Rahu": 1, "Ketu": 7}
    DEBIL = {k: (v + 6) % 12 for k, v in EXALT.items()}
    OWN = {"Sun": [4], "Moon": [3], "Mars": [0, 7], "Mercury": [2, 5],
           "Jupiter": [8, 11], "Venus": [1, 6], "Saturn": [9, 10]}
    if planet in EXALT and sign_index == EXALT[planet]:
        return "Exalted"
    if planet in DEBIL and sign_index == DEBIL[planet]:
        return "Debilitated"
    if planet in OWN and sign_index in OWN[planet]:
        return "Own sign"
    return "—"


# ===========================================================================
# F)  CLOSING NARRATIVE BUILDERS for D1 and D9
# ===========================================================================
# These produce a final, prose-style synthesis that pulls together every
# detected effect (without re-explaining each planet) into a single story.

def _section_lines(sections: List[Dict], title_substring: str) -> List[str]:
    """Return all paragraph lines from any section whose title contains the substring."""
    out = []
    for s in sections:
        if title_substring.lower() in s["title"].lower():
            out.extend(s["paragraphs"])
    return out


def _strip_md(s: str) -> str:
    """Drop markdown emphasis so we can quote-as-prose without nested formatting."""
    return s.replace("**", "").replace("*", "").replace("_", "")


def _bullet_join(items: List[str]) -> str:
    return "; ".join(_strip_md(i).split(":", 1)[0].strip() for i in items if i)


def _closing_narrative_d1(chart: Dict, sections: List[Dict]) -> List[str]:
    planets = chart["planets"]
    lagna_sign = chart["lagna"]["sign"]
    lagna_idx = chart["lagna"]["sign_index"]
    asc_lord = SIGN_LORDS[lagna_idx]
    ll = _planet(planets, asc_lord)
    moon = _planet(planets, "Moon")
    sun = _planet(planets, "Sun")

    paras: List[str] = []

    # --- Opening sentence: the headline shape of the life ---
    paras.append(
        f"Read together as one weave, your chart tells the story of a **{lagna_sign}** "
        f"native whose central life-energy flows toward the affairs of "
        f"**House {ll['house']}** through the sign of **{ll['sign']}**. "
        f"Outwardly people meet a {lagna_sign} face; inwardly the mind lives as a "
        f"**{moon['sign']}** soul colored by the **{moon['nakshatra']}** nakshatra. "
        f"The ego is dressed in **{sun['sign']}** robes."
    )

    # --- Conjunctions: how the planets fuse ---
    conj_lines = _section_lines(sections, "Planetary Fusions")
    fusions = [l for l in conj_lines if l.startswith("*In ")]
    if fusions:
        paras.append(
            "The planetary fusions in this chart concentrate its narrative even further. "
            + " ".join(_strip_md(l) + "." for l in fusions[:6])
            + " These fusions are not separate forces — they act as single, blended currents "
              "in your psychology and circumstances."
        )

    # --- House clusters ---
    cluster_lines = _section_lines(sections, "House Clusters")
    houses_loaded = [l for l in cluster_lines if l.startswith("**House ")]
    if houses_loaded:
        paras.append(
            "Your karmic attention is unusually concentrated where the planets cluster. "
            + " ".join(_strip_md(l).split(":", 1)[0] for l in houses_loaded)
            + " — these are the *fields* where your life will most visibly play out, both "
              "in opportunity and in challenge."
        )

    # --- Yogas ---
    yoga_lines = _section_lines(sections, "Major Combined Yogas")
    real_yogas = [l for l in yoga_lines if l.startswith("**")]
    if real_yogas:
        names = []
        for y in real_yogas:
            head = _strip_md(y).split("—", 1)[0].strip()
            if head and head not in names:
                names.append(head)
        paras.append(
            f"Classical Parashari combinations active in your chart include: **{', '.join(names)}**. "
            f"Each of these is a *named pattern* that earlier seers identified as carrying a "
            f"specific destiny-imprint — together, they form a fingerprint of how the planets "
            f"will *actually behave* over the course of your life, beyond their individual significations."
        )

    # --- Sun-Moon dynamic ---
    sm_lines = _section_lines(sections, "Sun & Moon")
    if sm_lines:
        paras.append(
            "The dialogue between Sun and Moon — the very axis of consciousness in Jyotish — "
            "in your chart shows " + _strip_md(sm_lines[0]).lower().split(".")[0].strip() + ". "
            "This is the inner climate against which every other planetary effect plays out."
        )

    # --- Doshas ---
    dosha_lines = _section_lines(sections, "Dosha")
    if dosha_lines:
        bits = []
        for d in dosha_lines:
            for ln in _strip_md(d).split("\n"):
                ln = ln.strip()
                if ln.startswith("Mangal") or ln.startswith("Kala"):
                    bits.append(ln.split(".")[0])
        if bits:
            paras.append(
                "Of the classical warnings: " + "; ".join(bits) + ". "
                "These are not curses — they are *signposts* indicating where conscious "
                "remediation (mantra, charity, behavioural awareness) yields the greatest return."
            )

    # --- Closing sentence: the whole arc ---
    strong = sum(1 for p in planets if p["dignity"] in ("Exalted", "Own sign"))
    weak = sum(1 for p in planets if p["dignity"] == "Debilitated")
    paras.append(
        f"In sum, this is the chart of someone whose destiny is shaped less by individual "
        f"planets in isolation than by the **patterns they form together**. With "
        f"**{strong}** planet{'s' if strong != 1 else ''} carrying full strength and "
        f"**{weak}** planet{'s' if weak != 1 else ''} requiring conscious work, the chart "
        f"asks the native to honour the strong indications by *acting through them*, "
        f"and to soften the weaker ones through awareness, discipline and the classical "
        f"remedies. Read as a whole, the chart describes a life in which the central themes "
        f"—written by **{asc_lord}**, the **Moon in {moon['nakshatra']}**, and the busiest "
        f"houses—will keep returning, in different forms, until they are lived through."
    )

    return paras


def _closing_narrative_d9(d9_chart: Dict, d1_chart: Dict, sections: List[Dict]) -> List[str]:
    d9_lagna = d9_chart["lagna_sign"]
    d1_lagna = d1_chart["lagna"]["sign"]
    paras: List[str] = []

    paras.append(
        f"Drawing the threads of the Navamsa together: your soul-self rises in "
        f"**{d9_lagna}**, "
        + (f"distinct from your outer **{d1_lagna}** personality, "
           "meaning the inner-life vocabulary is different from the public one. "
           if d9_lagna != d1_lagna
           else f"the same as your outer **{d1_lagna}** personality — a rare "
                "Vargottama-Lagna alignment that grants integrity between what you appear "
                "to be and what you actually are. ")
        + "The Navamsa speaks to **maturity, marriage and dharma**, and its verdict "
        + "tends to surface visibly after the late twenties / mid-thirties."
    )

    # Vargottama planets
    vg_lines = _section_lines(sections, "Vargottama")
    if vg_lines:
        paras.append(
            "The planets that hold the same sign in both charts are your *most reliable engines* — "
            "what they promise, they actually deliver."
        )

    # Promotions / demotions
    pd_lines = _section_lines(sections, "Promotion")
    promoted = [l for l in pd_lines if "promoted" in l.lower()]
    demoted = [l for l in pd_lines if "demoted" in l.lower()]
    if promoted:
        names = [_strip_md(l).split(" ")[0].strip("*:") for l in promoted]
        paras.append(
            f"Maturity strengthens **{', '.join(names)}**: areas that struggle in early "
            f"life ripen with age and become the source of later success."
        )
    if demoted:
        names = [_strip_md(l).split(" ")[0].strip("*:") for l in demoted]
        paras.append(
            f"Conversely, **{', '.join(names)}** weaken in the Navamsa — the early promise "
            f"requires conscious effort and remediation to fully ripen, since the soul-level "
            f"support is reduced."
        )

    # Spouse synthesis
    spouse_lines = _section_lines(sections, "Spouse")
    if spouse_lines:
        paras.append(
            "On the marriage front, your D9 paints a coherent picture of the spouse and the "
            "kind of partnership-life that will form: the 7th sign, its lord's placement, "
            "and any planets in the 7th together describe both *who* the partner will be "
            "and *what kind of life* the marriage will create. Where delays or obstacles are "
            "indicated, classical remedies (worship of the 7th lord, mantra, charity) are "
            "recommended; where harmony is indicated, the marriage becomes one of the great "
            "supports of the second half of life."
        )

    # D9 yogas
    y_lines = _section_lines(sections, "Yogas Active in the Navamsa")
    real_y = [l for l in y_lines if l.startswith("**")]
    if real_y:
        names = []
        for y in real_y:
            h = _strip_md(y).split("—", 1)[0].strip()
            if h and h not in names:
                names.append(h)
        paras.append(
            f"The Navamsa-level yogas active in your chart — **{', '.join(names)}** — are "
            f"especially significant: a yoga that exists in the D9 actually *delivers* its "
            f"fruit in life, beyond mere potential."
        )

    # Closing
    paras.append(
        "Taken as one prose reading: the Navamsa says that beneath your everyday "
        f"**{d1_lagna}** persona lives a {d9_lagna} soul whose dharmic work is to mature "
        f"its character, build a partnership in keeping with that soul-nature, and let the "
        f"second half of life express what the first half only hinted at. The promise of "
        f"the D1 becomes the *fruit* of the D9 — and the Navamsa is the more honest "
        f"verdict on what your destiny really intends."
    )
    return paras


# ===========================================================================
# G)  GENERIC VARGA SYNTHESIS — the same combined-effect analysis for any D-chart
# ===========================================================================

# Each varga has a specific life-area significance. The synthesis prose is
# tailored so that conjunctions, clusters and yogas are interpreted *in the
# context of what that varga measures*.

VARGA_SIGNIFICANCE = {
    "D1":  ("Rasi (Birth Chart)",        "the whole of life — body, personality and overall destiny"),
    "D2":  ("Hora (Wealth)",             "wealth, financial accumulation and material resources"),
    "D3":  ("Drekkana (Siblings & Courage)", "siblings, courage, communication and short journeys"),
    "D4":  ("Chaturthamsa (Fortune & Property)", "fixed assets, real estate, mother's lineage and basic happiness"),
    "D5":  ("Panchamsa (Fame & Power)",  "fame, authority, charisma and the use of power"),
    "D6":  ("Shashtamsa (Health)",       "health, illness, enemies, debts and daily struggles"),
    "D7":  ("Saptamsa (Children)",       "children, progeny, creativity and the joy of progeny"),
    "D8":  ("Ashtamsa (Sudden Events)",  "longevity, sudden events, accidents and hidden transformations"),
    "D9":  ("Navamsa (Marriage & Dharma)", "the soul, marriage, the spouse and the planets' true fruit"),
    "D10": ("Dasamsa (Career)",          "career, profession, public action and worldly status"),
    "D11": ("Rudramsa (Destruction)",    "destruction, downfall, the end of things and karmic upheaval"),
    "D12": ("Dwadasamsa (Parents)",      "parents, ancestral lineage and inherited karma"),
    "D16": ("Shodasamsa (Vehicles & Comforts)", "vehicles, conveyances, luxuries and material comforts"),
    "D20": ("Vimsamsa (Spiritual Progress)", "spiritual practice, devotion, meditation and inner progress"),
    "D24": ("Chaturvimsamsa (Education)", "education, learning, scholarship and intellectual achievement"),
    "D27": ("Bhamsa / Nakshatramsa",     "innate strengths and weaknesses, general sturdiness, stamina"),
    "D30": ("Trimsamsa (Misfortunes & Character)", "misfortunes, weaknesses of character, evils and how they manifest"),
    "D40": ("Khavedamsa (Maternal Legacy)", "maternal-side karmic inheritance and auspicious/inauspicious effects"),
    "D45": ("Akshavedamsa (Paternal Legacy)", "paternal-side karmic inheritance and overall character refinement"),
    "D60": ("Shashtiamsa (Past Karma)",  "fine-grained past-life karma — the deepest layer of destiny"),
}


def synthesize_varga(varga_chart: Dict, d1_chart: Dict, gender: str = "unspecified") -> Dict:
    """
    Produce a combined-effect synthesis for any divisional chart.

    Includes:
      - Lagna of the varga
      - Conjunctions (with their classical effects)
      - House clusters (interpreted through the varga's life-area)
      - Major yogas (Mahapurusha, Yoga-karaka, Raja, Neecha-Bhanga)
      - Vargottama planets vs the D1
      - Closing narrative summary
    """
    code = varga_chart["code"]
    name, life_area = VARGA_SIGNIFICANCE.get(code, (varga_chart.get("name", code),
                                                    "this specific area of life"))
    planets = varga_chart["planets"]
    lagna_sign = varga_chart["lagna_sign"]
    lagna_idx = varga_chart["lagna_sign_index"]
    sections: List[Dict] = []

    # --- 1. Opening: what this varga measures and where its lagna falls ---
    sections.append({
        "title": f"What the {code} Reveals",
        "subtitle": f"{name} — Lagna in {lagna_sign}",
        "paragraphs": [
            f"The **{code} ({name})** examines **{life_area}**. "
            f"This chart's lagna falls in **{lagna_sign}**, meaning the very *frame* "
            f"through which {life_area} is experienced carries the qualities of {lagna_sign}.",
            "The synthesis below reads the planets *together* — by sign-fusion, "
            "by house cluster, and by classical yoga — to show the combined imprint on "
            f"this area of life, rather than the isolated effect of each graha.",
        ],
    })

    # --- 2. Conjunctions ---
    by_sign: Dict[int, List[str]] = {}
    for p in planets:
        by_sign.setdefault(p["sign_index"], []).append(p["name"])
    conj = [(SIGNS[s], names) for s, names in by_sign.items() if len(names) >= 2]
    if conj:
        cparas = [f"In the **{code}**, the following planetary fusions describe "
                  f"how forces blend in matters of {life_area}:"]
        for sign, names in conj:
            cparas.append(f"*In {sign}:* " + _conjunction_text(names))
        sections.append({
            "title": "Conjunctions in this Varga",
            "subtitle": f"{len(conj)} fusion{'s' if len(conj)>1 else ''}",
            "paragraphs": cparas,
        })

    # --- 3. House clusters in this varga ---
    house_count = {}
    for p in planets:
        house_count[p["house"]] = house_count.get(p["house"], 0) + 1
    busy = sorted([(h, n) for h, n in house_count.items() if n >= 2], key=lambda x: -x[1])
    if busy:
        cparas = [f"Within this chart of **{life_area}**, attention concentrates in:"]
        for h, n in busy[:3]:
            occupants = ", ".join(p["name"] for p in planets if p["house"] == h)
            cparas.append(
                f"**House {h} ({n} planets — {occupants}):** in the {code}, this house describes "
                f"a sub-aspect of {life_area} that draws disproportionate karmic weight in your life."
            )
        sections.append({
            "title": "Concentrated Houses in this Varga",
            "subtitle": "Where the chart focuses",
            "paragraphs": cparas,
        })

    # --- 4. Yogas at this varga level ---
    yparas = []
    yparas += _detect_mahapurusha(planets, lagna_idx)
    yparas += _detect_yoga_karaka(planets, lagna_sign)
    yparas += _detect_raja_yogas(planets, lagna_idx)
    yparas += _detect_neecha_bhanga(planets, lagna_idx)
    if yparas:
        sections.append({
            "title": f"Yogas Active in the {code}",
            "subtitle": "Pancha-Mahapurusha · Raja · Yoga-Karaka · Neecha-Bhanga",
            "paragraphs": [
                f"A yoga active in a divisional chart is said to deliver its effect "
                f"specifically in the *area* the chart governs — here, **{life_area}**:"
            ] + yparas,
        })

    # --- 5. Vargottama planets vs D1 ---
    d1_planets = d1_chart["planets"]
    vg = []
    for d1p in d1_planets:
        if d1p["name"] == "Lagna":
            continue
        vp = next((x for x in planets if x["name"] == d1p["name"]), None)
        if vp and vp["sign"] == d1p["sign"]:
            vg.append(d1p["name"])
    if vg:
        sections.append({
            "title": "Vargottama Planets (Same Sign in D1 and this Varga)",
            "subtitle": ", ".join(vg),
            "paragraphs": [
                f"The planet(s) **{', '.join(vg)}** occupy the same sign in both your D1 and this **{code}**. "
                f"This greatly amplifies their power *in the affairs of {life_area}* — "
                f"what they promise will be felt clearly in this domain of your life."
            ],
        })

    # --- 6. Closing narrative for this varga ---
    closing = _closing_narrative_varga(varga_chart, sections, life_area, d1_chart, gender)
    sections.append({
        "title": "What this Means for You — In Plain Language",
        "subtitle": f"Concrete predictions about {life_area}",
        "paragraphs": closing,
    })

    return {"chart": f"{code} — {name} Combined Synthesis", "sections": sections}


def _closing_narrative_varga(varga_chart: Dict, sections: List[Dict], life_area: str, d1_chart: Dict, gender: str = "unspecified") -> List[str]:
    """Plain-language, predictive prose tailored to this varga's life-area."""
    from .varga_insights import varga_plain_insight

    paras: List[str] = []
    paras.extend(varga_plain_insight(varga_chart, d1_chart, gender=gender))

    # 2. Translate any active yogas in this varga into plain language
    yoga_lines = _section_lines(sections, "Yogas Active")
    real_y = [l for l in yoga_lines if l.startswith("**")]
    if real_y:
        names = []
        for y in real_y:
            h = _strip_md(y).split("—", 1)[0].strip()
            if h and h not in names:
                names.append(h)
        paras.append(
            f"**On top of the natural pattern above**, the classical yogas active in this "
            f"chart ({', '.join(names)}) point to *named, recognised patterns* working "
            f"specifically in {life_area}. These are not vague tendencies — they are the "
            f"sort of pattern earlier seers identified by name because they recur "
            f"reliably. They strengthen the predictions above and add their own promised "
            f"effects to this area of your life."
        )

    # 3. Promotions/demotions or vargottama notes (if any cross-references exist)
    vg_lines = _section_lines(sections, "Vargottama")
    if vg_lines:
        paras.append(
            "Where a planet sits in the same sign in both your D1 and this divisional "
            "chart, its effect is *doubled and reliable* — what it promises in this area "
            "of your life will actually happen, not just remain a possibility."
        )

    # 4. Honest limit
    paras.append(
        "_These are tendencies, not fates — strong indications that you can work with, "
        "soften, or amplify through your own choices and (where suggested) classical "
        "remedies._"
    )

    return paras

