"""
Plain-language, predictive prose for each divisional chart.

Where `synthesis.py` does the structural detection (yogas, conjunctions,
clusters), this module turns that into *insightful, concrete narrative*
specific to each varga's life-area — written in everyday language for a
non-astrologer.

Each public function returns a list of paragraphs (markdown allowed).
"""

from __future__ import annotations
from typing import Dict, List


SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]


# ---------------------------------------------------------------------------
# Per-sign "tone" attributes — used by every varga template
# ---------------------------------------------------------------------------

SIGN_TONE = {
    "Aries": dict(
        pace="quickly and in bursts",
        style="bold, action-driven, pioneering",
        domain="leadership roles, sports, the military, surgery, engineering, sales, self-started ventures",
        early_late="early starts, fast wins, sometimes followed by lulls",
        body="head, brain, eyes, blood pressure",
        plain="bold, fast, action-first — you'd rather do than discuss"),
    "Taurus": dict(
        pace="slowly and steadily, with patience",
        style="grounded, sensual, value-building",
        domain="finance, banking, food, real estate, the arts, beauty, agriculture, luxury goods",
        early_late="slow starts that turn into very durable, comfortable establishments",
        body="throat, neck, vocal cords, thyroid, weight",
        plain="patient, comfort-loving and security-minded — you build things that last"),
    "Gemini": dict(
        pace="quickly, in many parallel tracks",
        style="communicative, intellectual, flexible",
        domain="writing, teaching, media, IT, sales, trading, journalism, short-form content",
        early_late="many shifts and side-tracks, with success coming through versatility",
        body="lungs, hands, shoulders, nervous system",
        plain="curious, talkative, quick-thinking — comfortable juggling many things at once"),
    "Cancer": dict(
        pace="cyclically, in tides of effort and rest",
        style="nurturing, emotionally driven, family-centred",
        domain="hospitality, food, healthcare, real estate, family business, mother-and-child products",
        early_late="strongly shaped by family circumstances; rises through emotional investment",
        body="chest, stomach, breasts, lining of organs",
        plain="caring and family-oriented — you act on feeling and value emotional security"),
    "Leo": dict(
        pace="dramatically, with peaks of recognition",
        style="dignified, leadership-oriented, expressive",
        domain="government, performance, entertainment, executive roles, politics, jewellery, gold trade",
        early_late="visible from a young age but reaches its real throne in mid-life",
        body="heart, spine, upper back",
        plain="proud, generous and expressive — you do things in a big, visible, dignified way"),
    "Virgo": dict(
        pace="methodically, with continuous refinement",
        style="precise, service-oriented, analytical",
        domain="healthcare, accounting, IT, editing, research, skilled craft, customer service",
        early_late="grows through accumulated expertise; recognition comes from quality of work",
        body="intestines, digestion, skin",
        plain="careful, detail-loving and quietly helpful — you'd rather get it right than get it big"),
    "Libra": dict(
        pace="diplomatically, paced by relationships",
        style="harmonious, partnership-driven, aesthetic",
        domain="law, design, counselling, fashion, beauty, hospitality, diplomacy, trade",
        early_late="success arrives through partnerships and through a balanced reputation",
        body="kidneys, lower back, skin, sugar metabolism",
        plain="fair-minded, social and beauty-loving — your decisions are shaped by what's harmonious for everyone"),
    "Scorpio": dict(
        pace="intensely, in transformative waves",
        style="deep, secretive, penetrating, all-or-nothing",
        domain="research, surgery, finance, occult sciences, psychology, investigation, mining, oil",
        early_late="long underground build-up followed by sudden, dramatic emergence",
        body="reproductive organs, eliminations, hidden inflammations",
        plain="deep, intense and private — you go all-in on what matters and dislike anything superficial"),
    "Sagittarius": dict(
        pace="expansively, with bursts of opportunity",
        style="philosophical, optimistic, teaching-oriented, ethical",
        domain="law, religion, higher education, publishing, travel, finance, advisory roles",
        early_late="grows steadily through wisdom, faith, and good fortune",
        body="hips, thighs, liver, sciatic nerve",
        plain="optimistic, big-picture and freedom-loving — driven by meaning, principles and adventure"),
    "Capricorn": dict(
        pace="slowly but very durably",
        style="disciplined, structured, ambitious, conservative",
        domain="government, large institutions, banking, mining, construction, real estate, law",
        early_late="late but lasting; the position you reach is hard for others to displace",
        body="bones, knees, joints, teeth, skin",
        plain="disciplined, ambitious and patient — you play the long game and respect structure"),
    "Aquarius": dict(
        pace="unconventionally, in unexpected leaps",
        style="humanitarian, technological, group-driven, future-oriented",
        domain="technology, science, social causes, large networks, NGOs, electronics, astrology",
        early_late="rises through unusual paths or large groups, often after a non-linear career",
        body="ankles, calves, circulation, nervous system",
        plain="independent, idea-driven and unconventional — drawn to causes, groups and the new"),
    "Pisces": dict(
        pace="intuitively and fluidly",
        style="compassionate, imaginative, devotional, sometimes scattered",
        domain="art, healing, spirituality, music, charity, work involving water, foreign lands, hospitals",
        early_late="grows through faith, vision and service rather than direct ambition",
        body="feet, immune system, lymphatic system, fluid retention",
        plain="kind, imaginative and intuitive — you live more by feeling and faith than by hard logic"),
}


# How the planet-in-1st-of-this-varga colours the matter
PLANET_FLAVOR = {
    "Sun":     "adds authority and visibility but can also bring ego clashes or pressure from those in power",
    "Moon":    "adds emotional sensitivity, popularity with the public, and changeability",
    "Mars":    "adds drive, courage, and risk — energetic results, but also the possibility of conflict, accidents, or surgery",
    "Mercury": "adds intelligence, communication skill, youthfulness, and adaptability",
    "Jupiter": "is highly auspicious — adds wisdom, ethics, expansion, protection, and good fortune",
    "Venus":   "adds beauty, harmony, comfort, social grace, and supportive partners",
    "Saturn":  "adds delay, discipline, and structure — slow but lasting results, often through hard work",
    "Rahu":    "adds unconventional ambition, foreign or non-traditional flavours, and sudden rises and falls",
    "Ketu":    "adds detachment, spirituality, and unexpected losses — what one renounces here often becomes liberating",
}


# ---------------------------------------------------------------------------
# Per-varga insight templates — each returns 2–4 paragraphs of concrete prose
# ---------------------------------------------------------------------------

def _planets_in_1st(varga_chart: Dict) -> List[str]:
    return [p["name"] for p in varga_chart["planets"] if p["house"] == 1]


def _planets_in_house(varga_chart: Dict, house: int) -> List[str]:
    return [p["name"] for p in varga_chart["planets"] if p["house"] == house]


def _planet_flavor_sentence(planets: List[str], life_area_short: str) -> str:
    if not planets:
        return ""
    bits = []
    for p in planets:
        if p in PLANET_FLAVOR:
            bits.append(f"**{p}** {PLANET_FLAVOR[p]}")
    if not bits:
        return ""
    if len(bits) == 1:
        return f"With {bits[0]}, expect that flavour to colour your {life_area_short}."
    return (f"With {', '.join(bits[:-1])}, and {bits[-1]} all influencing the matter, "
            f"these qualities will mix together in your {life_area_short}.")


# ---- D2 — Wealth ----------------------------------------------------------

def insight_d2(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    return [
        f"**Your relationship with money:** wealth tends to be built {t['pace']} and in a "
        f"{t['style']} way. Money is most likely to flow through **{t['domain']}** — these "
        f"are the kinds of work, businesses or investments where your earning karma flows easily.",
        _planet_flavor_sentence(in1, "wealth pattern") or
            "No planets occupy the 1st of the D2, so the wealth pattern follows the sign's natural tone above without strong over-rides.",
        f"**Practically:** look for ways to earn that fit a *{t['style']}* temperament. "
        f"Trying to make money in fields opposite to your nature will feel like swimming "
        f"upstream. Saving and spending will both reflect a **{sign}** flavour — "
        f"learn to honour that rather than fight it.",
    ]


# ---- D3 — Siblings & Courage ----------------------------------------------

def insight_d3(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    in3 = _planets_in_house(varga_chart, 3)
    sib_para = ""
    if in3:
        sib_para = f"Planets in the 3rd of this varga ({', '.join(in3)}) directly describe your siblings and your daring side."
    return [
        f"**Siblings, courage and short journeys:** in this area of life you operate "
        f"{t['pace']}, with a {t['style']} approach. Younger siblings — or your own "
        f"capacity for bold action — carry a **{sign}** flavour.",
        _planet_flavor_sentence(in1, "courage and sibling matters") or
            "No planets in the 1st of this varga; the sign's tone holds without strong colouring.",
        sib_para or "No planets sit in the 3rd of this varga; sibling matters are read from the sign and lord rather than direct occupants.",
    ]


# ---- D4 — Property & Fortune ----------------------------------------------

def insight_d4(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    return [
        f"**Property, home, and overall fortune:** assets and a comfortable home are likely "
        f"to come to you {t['pace']}. The kinds of property and lifestyle that suit you are "
        f"**{t['domain']}** flavoured — that is, you will be happiest with a home and assets "
        f"that match a {t['style']} temperament.",
        _planet_flavor_sentence(in1, "fortune and home life"),
        f"**In practical terms:** don't chase assets that don't fit a *{sign}* nature. "
        f"Your fortune grows where your inner style and the outer asset agree.",
    ]


# ---- D5 — Fame & Power ----------------------------------------------------

def insight_d5(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    return [
        f"**Fame, charisma and the use of power:** your influence over others tends to be "
        f"{t['style']} in flavour, and tends to grow {t['pace']}. You'll be recognised "
        f"most in spheres connected to **{t['domain']}**.",
        _planet_flavor_sentence(in1, "reputation and influence"),
        f"Use of power will succeed when it stays true to a *{sign}* style; trying to "
        f"impress in a way that doesn't fit your nature usually backfires.",
    ]


# ---- D6 — Health & Enemies ------------------------------------------------

def insight_d6(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    in6 = _planets_in_house(varga_chart, 6)
    weak_house = ""
    if in6:
        weak_house = (f"Planets in the 6th of this varga ({', '.join(in6)}) are the most "
                      f"sensitive points for illness, conflict and debt — pay extra attention here.")
    return [
        f"**Health and conflict pattern:** your body's vulnerabilities cluster around "
        f"**{t['body']}**. Stress shows up in your system in a {t['style']} way — meaning "
        f"that to stay well you'll want lifestyle habits and exercise that suit a *{sign}* "
        f"constitution rather than a fashionable trend.",
        _planet_flavor_sentence(in1, "health and conflict pattern") or
            "No planets occupy the 1st of this varga, so the sign's natural tone above holds without override.",
        weak_house or "No planets sit in the 6th of this varga; conflicts and illness are not strongly indicated.",
        f"**Practically:** routine, sleep, food and exercise tuned to a {sign} body and "
        f"temperament prevent more disease than any one-off cure.",
    ]


# ---- D7 — Children --------------------------------------------------------

def insight_d7(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    in5 = _planets_in_house(varga_chart, 5)
    benefic_in_5 = any(p in ("Jupiter", "Venus", "Moon", "Mercury") for p in in5)
    malefic_in_5 = any(p in ("Sun", "Mars", "Saturn", "Rahu", "Ketu") for p in in5)
    timing = ""
    if "Saturn" in in5 or "Saturn" in in1 or "Ketu" in in5:
        timing = ("There may be **delays or some difficulty** around having children — "
                  "patience, medical guidance and classical remedies are advisable.")
    elif "Jupiter" in in5 or "Jupiter" in in1:
        timing = "Jupiter's involvement is **highly auspicious** — children are likely to be wise, healthy, and a great source of joy."
    elif benefic_in_5 and not malefic_in_5:
        timing = "The indications around children are **predominantly positive** — a smooth experience is likely."
    return [
        f"**Children, creativity, and progeny:** your experience of having and raising "
        f"children carries a **{sign}** flavour — you will tend to relate to them in a "
        f"{t['style']} way, and parenting will move {t['pace']}.",
        _planet_flavor_sentence(in1, "experience of children"),
        timing or "Standard mixed indications around children — outcome depends on dasha periods and remedial measures.",
        "Your own creative output (art, projects, ideas — children of the mind) will also "
        f"carry the same {sign}-flavoured rhythm.",
    ]


# ---- D8 — Sudden events / longevity --------------------------------------

def insight_d8(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    return [
        f"**Sudden events, accidents and hidden transformations:** when sudden change "
        f"comes in your life — illness, accident, inheritance, surgery, a 'shock' — "
        f"it tends to arrive {t['pace']} and to play out in a {t['style']} fashion. The "
        f"areas of life this most affects relate to **{t['domain']}**.",
        _planet_flavor_sentence(in1, "experience of sudden events"),
        f"**Practical takeaway:** insurance, savings, regular health check-ups and "
        f"avoidance of unnecessary risk in the areas above will spare you a great deal.",
    ]


# ---- D10 — Career ---------------------------------------------------------

def insight_d10(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    in10 = _planets_in_house(varga_chart, 10)
    sat_in_1 = "Saturn" in in1
    return [
        f"**Your career path:** is likely to unfold {t['pace']} and in a {t['style']} way. "
        f"You will do best in fields like **{t['domain']}** — these are the sectors where "
        f"your professional karma flows most easily, where your effort gets recognised, "
        f"and where you will rise most naturally. {t['early_late'].capitalize()}.",
        _planet_flavor_sentence(in1, "professional life"),
        ("**Status and reputation:** planets in the 10th of this chart "
         f"({', '.join(in10)}) directly shape your public standing and how you are "
         f"perceived professionally.") if in10 else
        "No planets occupy the 10th of this chart, so your career-public-image is read mainly from the 10th sign and its lord.",
        ("**Pace caution:** with Saturn on the career-lagna, expect a slow rise — you "
         "may not reach your full position until your forties or later, but when you do, "
         "it will be very hard to displace.") if sat_in_1 else
        f"**Practical advice:** chase a career that fits a *{sign}* nature. Trying to "
        f"force yourself into a fundamentally opposite professional style will cost you "
        f"years; honouring this nature accelerates everything.",
    ]


# ---- D11 — Loss / destruction --------------------------------------------

def insight_d11(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    return [
        f"**Endings, losses and karmic upheaval:** when something in your life ends or "
        f"breaks down, it tends to do so {t['pace']} and in a {t['style']} manner. "
        f"This chart points to where you must learn to *let go* — usually in matters "
        f"connected to **{t['domain']}**.",
        _planet_flavor_sentence(in1, "experience of endings and losses"),
        f"**Practical takeaway:** the ending of one cycle is the start of the next. The "
        f"discipline this chart asks for is non-attachment in a *{sign}* style.",
    ]


# ---- D12 — Parents --------------------------------------------------------

def insight_d12(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    return [
        f"**Parents and ancestral lineage:** your relationship to your parents and the "
        f"karmic patterns you inherit from them carry a {t['style']} flavour. The themes "
        f"flowing down from your lineage are often connected to **{t['domain']}** and "
        f"unfold in your own life {t['pace']}.",
        _planet_flavor_sentence(in1, "relationship with parents and inherited patterns"),
        f"**Practical takeaway:** what your parents handed you — both gifts and unhealed "
        f"wounds — will tend to take a *{sign}* form in your life. Honouring lineage "
        f"(rituals, gratitude, healthy boundaries) eases the inherited karma.",
    ]


# ---- D16 — Vehicles & comforts -------------------------------------------

def insight_d16(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    return [
        f"**Vehicles, conveyances and material comforts:** the comforts that come to you "
        f"in life — your car, your home environment, your daily luxuries — tend to "
        f"arrive {t['pace']} and reflect a {t['style']} taste. Expect them to lean "
        f"toward **{t['domain']}**.",
        _planet_flavor_sentence(in1, "comforts and vehicles"),
        f"**Practical takeaway:** invest in comforts that match a *{sign}* nature. "
        f"Status-symbols copied from someone else's lifestyle rarely satisfy you here.",
    ]


# ---- D20 — Spirituality ---------------------------------------------------

def insight_d20(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    return [
        f"**Your spiritual path:** progress in meditation, devotion and inner practice "
        f"unfolds {t['pace']}, in a {t['style']} way. The kind of spirituality you'll "
        f"naturally take to is **{t['domain']}**-flavoured — meaning practices, teachers "
        f"and traditions that resonate with a *{sign}* nature will go furthest for you.",
        _planet_flavor_sentence(in1, "spiritual progress"),
        f"**Practical takeaway:** don't force a practice that's wrong for your "
        f"temperament. The most disciplined ascetic path may not suit a Pisces; the "
        f"most ecstatic devotional path may not suit a Capricorn. Match the practice "
        f"to your nature.",
    ]


# ---- D24 — Education ------------------------------------------------------

def insight_d24(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    return [
        f"**Education and intellectual achievement:** your learning style is "
        f"{t['style']}, and you progress through study {t['pace']}. The fields where "
        f"you will absorb knowledge most easily — and possibly hold formal "
        f"qualifications in — relate to **{t['domain']}**.",
        _planet_flavor_sentence(in1, "academic life and intellectual development"),
        f"**Practical takeaway:** if you're choosing a course of study, pick subjects "
        f"that match your {t['style']} nature. Forcing yourself into fields that don't "
        f"fit will cost you grades, time and confidence.",
    ]


# ---- D27 — Strengths & weaknesses ----------------------------------------

def insight_d27(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    return [
        f"**Your innate strengths and physical/mental stamina:** your basic durability "
        f"and constitution are {t['style']} in nature. You handle pressure and recover "
        f"from setback in a {t['pace']} way.",
        _planet_flavor_sentence(in1, "innate stamina and strength"),
        f"**Practical takeaway:** your stamina is sustainable when you live and work "
        f"in a {t['style']} rhythm. Trying to operate at someone else's pace burns you out.",
    ]


# ---- D30 — Misfortunes & character flaws ---------------------------------

def insight_d30(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    return [
        f"**Character weaknesses and how misfortunes show up:** the troubles in your "
        f"life — the recurring difficulties, the character traits you wrestle with — "
        f"tend to wear a {t['style']} dress. They surface {t['pace']} and most often "
        f"in matters connected to **{t['domain']}**.",
        _planet_flavor_sentence(in1, "pattern of misfortune and character weakness"),
        f"**Practical takeaway:** these are the *areas to watch*. Most misfortune in "
        f"life is patterned, not random. Awareness of your particular *{sign}* shadow "
        f"prevents more trouble than any remedy.",
    ]


# ---- D40 — Maternal-side karma -------------------------------------------

def insight_d40(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    return [
        f"**Karmic inheritance from your maternal lineage:** the gifts and burdens "
        f"flowing down through your mother's family take a {t['style']} form in your "
        f"life. They influence matters connected to **{t['domain']}** and surface {t['pace']}.",
        _planet_flavor_sentence(in1, "maternal-side inheritance"),
        f"**Practical takeaway:** healing the maternal lineage (gratitude practices, "
        f"reconciliation, rituals honouring the mother and grandmother) often releases "
        f"surprising blocks in this area of life.",
    ]


# ---- D45 — Paternal-side karma & character refinement --------------------

def insight_d45(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    return [
        f"**Karmic inheritance from your paternal lineage and your overall character "
        f"refinement:** the gifts and burdens flowing down through your father's family "
        f"take a {t['style']} form. They influence matters connected to **{t['domain']}** "
        f"and unfold {t['pace']}.",
        _planet_flavor_sentence(in1, "paternal-side inheritance and refinement"),
        f"**Practical takeaway:** the more you refine yourself in a *{sign}* style "
        f"(its discipline, its virtue), the more this chart's blessings flow.",
    ]


# ---- D60 — Past karma -----------------------------------------------------

def insight_d60(varga_chart: Dict, d1_chart: Dict) -> List[str]:
    sign = varga_chart["lagna_sign"]; t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    return [
        f"**Past-life karma — the deepest layer of destiny:** the most fundamental "
        f"karma you carry into this lifetime takes a {t['style']} form. It expresses "
        f"itself {t['pace']} and most strongly in matters connected to **{t['domain']}**. "
        f"This is the level at which the *real reasons* behind your destiny live — beneath "
        f"personality, beneath circumstance.",
        _planet_flavor_sentence(in1, "deepest karmic patterns"),
        f"**Practical takeaway:** what you cannot change, you can *transform* — through "
        f"awareness, prayer, devotion and conscious living in keeping with a *{sign}* "
        f"nature. The D60 says this is the soil; the rest of the chart is what you grow in it.",
    ]


# ---------------------------------------------------------------------------
# Public dispatcher
# ---------------------------------------------------------------------------

INSIGHT_FUNCTIONS = {
    "D2":  insight_d2,
    "D3":  insight_d3,
    "D4":  insight_d4,
    "D5":  insight_d5,
    "D6":  insight_d6,
    "D7":  insight_d7,
    "D8":  insight_d8,
    "D10": insight_d10,
    "D11": insight_d11,
    "D12": insight_d12,
    "D16": insight_d16,
    "D20": insight_d20,
    "D24": insight_d24,
    "D27": insight_d27,
    "D30": insight_d30,
    "D40": insight_d40,
    "D45": insight_d45,
    "D60": insight_d60,
}


def varga_plain_insight(varga_chart: Dict, d1_chart: Dict, gender: str = "unspecified") -> List[str]:
    """Return a list of plain-language paragraphs predicting the matters of this varga.
    Falls back to a generic template for any varga without a specific function.
    `gender` is currently used only by D9 (and through it, marriage references)."""
    code = varga_chart["code"]
    fn = INSIGHT_FUNCTIONS.get(code)
    if fn is not None:
        return fn(varga_chart, d1_chart)
    # Generic fallback
    sign = varga_chart["lagna_sign"]
    t = SIGN_TONE[sign]
    in1 = _planets_in_1st(varga_chart)
    return [
        f"This area of your life carries a {t['style']} flavour and unfolds {t['pace']}. "
        f"It connects most often with **{t['domain']}**.",
        _planet_flavor_sentence(in1, "this area of life"),
    ]


# ---------------------------------------------------------------------------
# D1 plain-language insight — for the BIRTH chart (overall life)
# ---------------------------------------------------------------------------

def insight_d1(d1_chart: Dict) -> List[str]:
    """Plain-language predictions for the D1 (overall life)."""
    sign = d1_chart["lagna"]["sign"]
    t = SIGN_TONE[sign]

    planets = d1_chart["planets"]
    moon = next((p for p in planets if p["name"] == "Moon"), None)
    sun = next((p for p in planets if p["name"] == "Sun"), None)
    in1 = [p["name"] for p in planets if p.get("name") != "Lagna" and p.get("house") == 1]

    paras = [
        f"**Your overall life-style:** life will tend to unfold {t['pace']}, with a "
        f"{t['style']} approach. The fields and flavours that suit you most are "
        f"**{t['domain']}** — these are the areas where your effort flows naturally and "
        f"where you'll feel most alive. {t['early_late'].capitalize()}.",
    ]

    flavor = _planet_flavor_sentence(in1, "personality and life-direction")
    if flavor:
        paras.append(flavor)

    if moon:
        m_t = SIGN_TONE.get(moon["sign"], None)
        if m_t:
            paras.append(
                f"**Your inner emotional life** is shaped by the Moon in **{moon['sign']}** "
                f"({moon['nakshatra']}, pada {moon['nakshatra_pada']}) — meaning emotionally "
                f"you operate in a {m_t['style']} way and need rhythms that move {m_t['pace']}. "
                f"This is the *real you* on the inside, even if the outside looks different."
            )

    if sun:
        s_t = SIGN_TONE.get(sun["sign"], None)
        if s_t:
            paras.append(
                f"**Your sense of self and authority** carries a **{sun['sign']}** quality — "
                f"you are at your best when you can lead or express yourself in a "
                f"{s_t['style']} way. Power exercised against this nature usually backfires."
            )

    paras.append(
        f"**Body and health to watch:** your constitution is wired toward **{t['body']}** — "
        f"these are the parts of the body to keep an eye on, and the areas where stress "
        f"will tend to show up first."
    )

    paras.append(
        f"**Practical takeaway:** the more you live, work, marry, study and rest in a way "
        f"that honours a *{sign}* nature, the more your life will flow. Trying to live "
        f"someone else's pattern creates friction; living your own creates ease and success."
    )

    return paras


# ---------------------------------------------------------------------------
# D9 plain-language insight — for the NAVAMSA (marriage, soul, dharma)
# ---------------------------------------------------------------------------

def insight_d9_plain(d9_chart: Dict, d1_chart: Dict, gender: str = "unspecified") -> List[str]:
    """Plain-language predictions for the D9 (marriage / inner self / dharma)."""
    d9_sign = d9_chart["lagna_sign"]
    d1_sign = d1_chart["lagna"]["sign"]
    t = SIGN_TONE[d9_sign]
    d9_planets = d9_chart["planets"]
    spouse_word = {"female": "husband", "male": "wife"}.get(gender, "spouse")

    seventh_idx = (d9_chart["lagna_sign_index"] + 6) % 12
    seventh_sign = SIGNS[seventh_idx]
    s_t = SIGN_TONE[seventh_sign]
    in7 = [p["name"] for p in d9_planets if p["house"] == 7]

    paras = []

    # Inner self
    paras.append(
        f"**Your inner / soul-level self** is **{d9_sign}** flavoured. Beneath the "
        f"{d1_sign}-style outer personality you show the world, you are actually a "
        f"{t['style']} person who matures {t['pace']}. After about your mid-thirties — "
        f"and especially after marriage — this inner nature comes through more strongly "
        f"than your outer one."
    )

    # Spouse
    spouse_sentence = (
        f"**Your {spouse_word}** is most likely to be a {s_t['style']} person, often connected "
        f"with **{s_t['domain']}**. The marriage relationship will move {s_t['pace']}."
    )
    if in7:
        bits = []
        for p in in7:
            if p in PLANET_FLAVOR:
                bits.append(f"**{p}** ({PLANET_FLAVOR[p]})")
        if bits:
            spouse_sentence += f" On top of that, " + ", ".join(bits) + f" — these qualities will be visible in your {spouse_word} and in the marriage."
    paras.append(spouse_sentence)

    # Quality of marriage hint
    benefic_in_7 = any(p in ("Jupiter", "Venus", "Moon", "Mercury") for p in in7)
    malefic_in_7 = any(p in ("Mars", "Saturn", "Rahu", "Ketu") for p in in7)
    if "Saturn" in in7 or "Ketu" in in7:
        paras.append(
            "**Marriage timing:** there may be **delay** in marriage, or a more mature "
            "or unconventional path to it. Patience and the classical remedies (Friday "
            "Lakshmi observance, charity to women) help."
        )
    elif "Jupiter" in in7 or "Venus" in in7:
        paras.append(
            "**Marriage timing:** the indications are **strongly positive** — a happy, "
            "supportive partnership is on the cards, and marriage can be a major source "
            "of joy and growth."
        )
    elif benefic_in_7 and not malefic_in_7:
        paras.append("**Marriage timing:** indications around marriage are predominantly favourable.")

    # Dharma
    paras.append(
        f"**Your soul's dharma** — the inner work this lifetime is asking from you — has a "
        f"**{d9_sign}** flavour. The path that fulfils you spiritually and morally will "
        f"feel {t['style']}, not someone else's style. Your real growth comes through "
        f"{t['style']}-flavoured discipline, not through borrowed traditions."
    )

    # Vargottama check
    vg = []
    for d1p in d1_chart["planets"]:
        if d1p["name"] == "Lagna":
            continue
        d9p = next((x for x in d9_planets if x["name"] == d1p["name"]), None)
        if d9p and d9p["sign"] == d1p["sign"]:
            vg.append(d1p["name"])
    if vg:
        paras.append(
            f"**Reliable engines of your destiny:** the planet(s) **{', '.join(vg)}** sit "
            f"in the same sign in both your D1 and D9. This is called *Vargottama*. What "
            f"these planets promise will *actually happen* in your life — not just remain "
            f"a possibility. Treat these as your most dependable strengths."
        )

    paras.append(
        f"**Practical takeaway:** marry, mature and grow spiritually in a way that fits "
        f"your *{d9_sign}* inner nature, not your *{d1_sign}* outer one. The first half "
        f"of life often goes by what the world sees; the second half goes by what your "
        f"soul really is."
    )
    return paras


# ---------------------------------------------------------------------------
# Compact summaries for the "Life Story" overview card
# ---------------------------------------------------------------------------
# These produce a SINGLE plain-English paragraph per chart — short, scannable,
# and free of jargon — to be shown together as one continuous narrative.

CHART_TITLES = {
    "D1":  "Your overall life",
    "D2":  "Money & wealth",
    "D3":  "Siblings & courage",
    "D4":  "Home, property & fortune",
    "D5":  "Fame & influence",
    "D6":  "Health & conflicts",
    "D7":  "Children & creativity",
    "D8":  "Sudden events & longevity",
    "D9":  "Marriage & inner self",
    "D10": "Career & profession",
    "D11": "Endings & losses",
    "D12": "Parents & lineage",
    "D16": "Vehicles & comforts",
    "D20": "Spiritual life",
    "D24": "Education & learning",
    "D27": "Stamina & strength",
    "D30": "Character flaws & misfortunes",
    "D40": "Maternal-side karma",
    "D45": "Paternal-side karma & refinement",
    "D60": "Past-life karma",
}


def life_story_summary(code: str, sign: str, life_area: str, gender: str = "unspecified") -> str:
    """Return a single plain-English paragraph for the 'Life Story' card."""
    t = SIGN_TONE[sign]
    title = CHART_TITLES.get(code, life_area)
    plain = t["plain"]   # short plain-English description of the sign's nature
    spouse_word = {"female": "husband", "male": "wife"}.get(gender, "spouse / partner")

    if code == "D1":
        return (
            f"**Your overall life** unfolds {t['pace']}, in a {t['style']} way. "
            f"In plain terms, you are **{plain}**. "
            f"The fields that suit you most are **{t['domain']}** — these are where your "
            f"effort flows naturally and where you are likely to find the deepest "
            f"satisfaction. {t['early_late'].capitalize()}. The body areas to watch are "
            f"{t['body']}."
        )
    if code == "D9":
        return (
            f"**Marriage and your inner self** carry a **{sign}** quality — meaning "
            f"underneath, you are **{plain}**. Your soul-self matures {t['pace']}, in a "
            f"{t['style']} way, and tends to come through more strongly after the "
            f"mid-thirties. Your marriage and your {spouse_word} will reflect this inner "
            f"nature more than your outer personality."
        )
    if code == "D2":
        return (f"**Money** comes most easily through **{t['domain']}**, built {t['pace']} "
                f"and in a {t['style']} way. In practice, this means you'll save and spend "
                f"like someone who is **{plain}** — that is your natural money-style, and "
                f"trying to copy a very different style usually backfires.")
    if code == "D3":
        return (f"**Courage and siblings:** you act bravely in a {t['style']} manner, "
                f"and your daring shows up most {t['pace']}. In simple terms, your way "
                f"of being brave is to be **{plain}**. Sibling relationships also carry "
                f"that same tone.")
    if code == "D4":
        return (f"**Home, property and basic happiness:** you'll be most content with a "
                f"home and assets that match someone who is **{plain}** — likely connected "
                f"to **{t['domain']}**. Wealth in fixed assets builds {t['pace']}.")
    if code == "D5":
        return (f"**Fame and influence:** you carry weight when you act in a {t['style']} "
                f"way — which in plain terms means being **{plain}**. Recognition grows "
                f"{t['pace']}, especially in spheres of **{t['domain']}**.")
    if code == "D6":
        return (f"**Health:** your body's vulnerable points are **{t['body']}**. Stress "
                f"shows up here first. Lifestyle and exercise tuned to a {t['style']} "
                f"constitution — that is, the kind of routine a **{plain}** person needs — "
                f"will keep you well; copying someone else's regime usually backfires.")
    if code == "D7":
        return (f"**Children and your own creative output:** experiences with children "
                f"unfold {t['pace']} and feel {t['style']}. In plain terms, you'll relate "
                f"to children — and to your own creative work — like someone who is "
                f"**{plain}**.")
    if code == "D8":
        return (f"**Sudden events and longevity:** when shocks come — accident, illness, "
                f"sudden gain or loss — they tend to arrive {t['pace']}, in a {t['style']} "
                f"manner, and most often around matters of **{t['domain']}**. Insurance "
                f"and prudence in those areas pay off.")
    if code == "D10":
        return (f"**Career:** your professional path moves {t['pace']}, in a {t['style']} "
                f"way. Plainly, you work best as someone who is **{plain}**. You will rise "
                f"most naturally in fields like **{t['domain']}**. {t['early_late'].capitalize()}. "
                f"Trying to force yourself into a totally opposite professional style "
                f"costs years.")
    if code == "D11":
        return (f"**Endings and losses:** when something in your life ends, it does so "
                f"{t['pace']} and in a {t['style']} way. The lesson is to let go like "
                f"someone who is **{plain}** — the close of one cycle clears the ground "
                f"for the next.")
    if code == "D12":
        return (f"**Parents and inherited patterns:** the gifts and burdens you carry "
                f"from your parents take a shape that is **{plain}**, often around "
                f"**{t['domain']}**. Honouring your lineage eases the inherited karma.")
    if code == "D16":
        return (f"**Vehicles and material comforts:** the comforts you most enjoy will "
                f"suit someone who is **{plain}** — leaning toward **{t['domain']}**. "
                f"Status-symbols copied from others rarely satisfy you here.")
    if code == "D20":
        return (f"**Spiritual life:** your real growth comes through {t['style']} practice "
                f"— meaning the kind of path that suits a **{plain}** person. Approaches "
                f"related to **{t['domain']}** will resonate most. Progress is {t['pace']}.")
    if code == "D24":
        return (f"**Education and learning:** you absorb knowledge in a {t['style']} way, "
                f"progressing {t['pace']}. Practically, you study best as someone who is "
                f"**{plain}**. Subjects connected to **{t['domain']}** will come most "
                f"easily and may form your formal qualifications.")
    if code == "D27":
        return (f"**Innate stamina:** your basic durability is {t['style']} in nature — "
                f"sustainable when you live and work in the rhythm of someone who is "
                f"**{plain}**. Borrowing someone else's pace will burn you out.")
    if code == "D30":
        return (f"**Character weaknesses and misfortunes:** the troubles in your life "
                f"have a {t['style']} pattern — the kind a **{plain}** person typically "
                f"struggles with. They recur in matters of **{t['domain']}**. Awareness "
                f"of these patterns prevents most of the trouble.")
    if code == "D40":
        return (f"**Karma from your mother's side:** the inheritance flowing down through "
                f"your maternal lineage influences matters of **{t['domain']}** in a "
                f"{t['style']} way — meaning it shapes you to be **{plain}**. Healing and "
                f"honouring the maternal side often releases surprising blocks.")
    if code == "D45":
        return (f"**Karma from your father's side and overall character refinement:** the "
                f"paternal inheritance shapes matters of **{t['domain']}** in a {t['style']} "
                f"way. The more you refine yourself as a **{plain}** person, the more "
                f"this chart's blessings flow.")
    if code == "D60":
        return (f"**Past-life karma — the deepest layer of destiny:** the most "
                f"fundamental karma you carry takes the shape of someone who is "
                f"**{plain}**, expressed most strongly in matters of **{t['domain']}**. "
                f"This is the soil your whole life grows in — what you cannot change, "
                f"you can transform through awareness and devotion.")
    # generic fallback
    return (f"**{title}:** carries a {t['style']} flavour — meaning the qualities of "
            f"someone who is **{plain}**. Linked most often to **{t['domain']}**.")


