"""
FastAPI server entry point for the Vedic astrology app.

Endpoints:
  GET  /                  -> serves the SPA frontend
  POST /api/chart         -> compute full chart from form inputs
  GET  /api/geocode       -> resolve a place name to lat/lon/timezone
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .astrology import compute_chart, vimshottari_periods
from .divisional import compute_all_vargas
from .predictions import generate_predictions, find_current_dasha
from .detailed_analysis import detailed_d1_analysis, detailed_d9_analysis
from .synthesis import synthesize_d1, synthesize_d9, synthesize_varga
from .geocoding import geocode_place, timezone_for, offset_hours
from .translate import translate_payload, LANGUAGES

ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend"

app = FastAPI(title="Vedic Astrology App", version="1.0.0")


class ChartRequest(BaseModel):
    name: Optional[str] = Field(default="Native")
    date: str = Field(..., description="YYYY-MM-DD")
    time: str = Field(..., description="HH:MM (24-hour, local)")
    place: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    timezone: Optional[str] = Field(
        default=None,
        description="IANA name (e.g. Asia/Kolkata) OR signed hours offset like '+5:30'",
    )
    lang: Optional[str] = Field(
        default="en",
        description="Output language code: en, ml, ta, kn, te, hi, mr, gu, fr, es, ar, zh-CN, de",
    )
    gender: Optional[str] = Field(
        default="unspecified",
        description="Native's gender: 'female', 'male', or 'unspecified'. Tunes spouse and gendered phrasings.",
    )


def _parse_offset(value: str) -> Optional[float]:
    """Try to parse '+5:30', '-04:00', '5.5' style offsets."""
    s = value.strip()
    try:
        if ":" in s:
            sign = -1 if s.startswith("-") else 1
            s2 = s.lstrip("+-")
            h, m = s2.split(":")
            return sign * (int(h) + int(m) / 60.0)
        return float(s)
    except Exception:
        return None


@app.get("/api/languages")
def api_languages():
    """Return the list of supported output languages."""
    return [{"code": code, "name": name} for code, (name, _) in LANGUAGES.items()]


@app.get("/api/geocode")
def api_geocode(q: str):
    if not q or len(q.strip()) < 2:
        raise HTTPException(400, "Query too short")
    res = geocode_place(q)
    if res is None:
        raise HTTPException(404, f"Could not geocode '{q}'")
    lat, lon, name = res
    tz = timezone_for(lat, lon)
    return {"latitude": lat, "longitude": lon, "display_name": name, "timezone": tz}


@app.post("/api/chart")
def api_chart(req: ChartRequest):
    # ---- Resolve location ----
    lat, lon = req.latitude, req.longitude
    place_name = req.place or ""
    if (lat is None or lon is None) and req.place:
        geo = geocode_place(req.place)
        if geo is None:
            raise HTTPException(404, f"Could not geocode place '{req.place}'")
        lat, lon, place_name = geo
    if lat is None or lon is None:
        raise HTTPException(400, "Provide either latitude/longitude or a place name.")

    # ---- Parse local birth datetime ----
    try:
        birth_local = datetime.strptime(f"{req.date} {req.time}", "%Y-%m-%d %H:%M")
    except ValueError:
        raise HTTPException(400, "Invalid date/time format. Expected YYYY-MM-DD and HH:MM.")

    # ---- Resolve timezone offset ----
    tz_name: Optional[str] = None
    offset: Optional[float] = None
    if req.timezone:
        offset = _parse_offset(req.timezone)
        if offset is None:
            # Treat as IANA name
            try:
                offset = offset_hours(req.timezone, birth_local)
                tz_name = req.timezone
            except Exception:
                raise HTTPException(400, f"Unknown timezone '{req.timezone}'.")
    if offset is None:
        # Auto-detect from location, accounting for DST at the *historical* date
        tz_name = timezone_for(lat, lon)
        if tz_name is None:
            raise HTTPException(400, "Could not determine timezone from coordinates; please supply one.")
        offset = offset_hours(tz_name, birth_local)

    # ---- Compute chart ----
    from datetime import timedelta
    chart = compute_chart(birth_local, offset, lat, lon)
    moon = next(p for p in chart["planets"] if p["name"] == "Moon")
    birth_utc = (birth_local - timedelta(hours=offset)).replace(tzinfo=timezone.utc)

    dashas = vimshottari_periods(moon["longitude"], birth_utc)
    current_dasha = find_current_dasha(dashas, datetime.now(timezone.utc))

    vargas = compute_all_vargas(chart["planets"], chart["lagna"]["longitude"])
    predictions = generate_predictions(chart, current_dasha)

    # Normalise gender input
    gender = (req.gender or "unspecified").strip().lower()
    if gender not in ("female", "male", "unspecified"):
        gender = "unspecified"

    # Deep narrative analyses for the two most important charts
    d1_detailed = detailed_d1_analysis(chart)
    d9_chart = next(v for v in vargas if v["code"] == "D9")
    d9_detailed = detailed_d9_analysis(d9_chart, chart["planets"], gender=gender)

    # Combined-effect synthesis (yogas, conjunctions, D1↔D9 comparison)
    d1_synthesis = synthesize_d1(chart, gender=gender)
    d9_synthesis = synthesize_d9(d9_chart, chart, gender=gender)

    # Per-varga combined synthesis for every D-chart (D2–D60).
    varga_syntheses = {
        v["code"]: synthesize_varga(v, chart, gender=gender)
        for v in vargas
        if v["code"] not in ("D1", "D9")
    }

    # ---- chart_extras: full content shown UNDER each chart's tab ----
    # (D1 and D9 get detailed + synthesis; others get the per-varga synthesis.)
    chart_extras = {}
    for v in vargas:
        code = v["code"]
        if code == "D1":
            chart_extras["D1"] = {
                "sections": d1_detailed["sections"] + d1_synthesis["sections"]
            }
        elif code == "D9":
            chart_extras["D9"] = {
                "sections": d9_detailed["sections"] + d9_synthesis["sections"]
            }
        else:
            chart_extras[code] = {"sections": varga_syntheses[code]["sections"]}

    # ---- life_story: one short plain-English paragraph for EACH chart ----
    from .varga_insights import life_story_summary, CHART_TITLES
    life_story = []
    for v in vargas:
        code = v["code"]
        life_story.append({
            "code": code,
            "title": CHART_TITLES.get(code, v["name"]),
            "varga_name": v["name"],
            "paragraph": life_story_summary(code, v["lagna_sign"],
                                            v["name"], gender=gender),
        })

    return JSONResponse(translate_payload({
        "input": {
            "name": req.name,
            "date": req.date,
            "time": req.time,
            "place": place_name or req.place,
            "latitude": lat,
            "longitude": lon,
            "timezone": tz_name or f"{offset:+.2f}h",
            "tz_offset_hours": offset,
            "language": req.lang or "en",
            "gender": gender,
        },
        "ayanamsa": {
            "name": "Lahiri (Chitrapaksha)",
            "value_degrees": round(chart["ayanamsa"], 6),
        },
        "lagna": chart["lagna"],
        "houses": chart["houses"],
        "planets": chart["planets"],
        "vargas": vargas,
        "dashas": dashas[:9],          # show first ~9 mahadashas
        "current_dasha": current_dasha,
        "predictions": predictions,
        "life_story": life_story,
        "chart_extras": chart_extras,
    }, req.lang or "en"))


# ---- Static frontend ----
if FRONTEND.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND)), name="static")

    @app.get("/", response_class=HTMLResponse)
    def index():
        return (FRONTEND / "index.html").read_text(encoding="utf-8")


# ---- Healthcheck (used by Render / Fly / Railway / k8s) ----
@app.get("/healthz")
def healthz():
    return {"status": "ok"}


# ---- CLI entry-point: `python -m backend.main` honours $PORT ----
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8000")),
        log_level="info",
    )
