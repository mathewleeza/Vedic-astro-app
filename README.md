# Vedic Astrology App

A complete sidereal (Vedic / Jyotisha) chart and prediction engine, built on
the **Swiss Ephemeris** — the same astronomical core used by professional
software like Jagannatha Hora and Parashara's Light. No paid API needed.

## Features

- **Inputs:** birth date, time, place, latitude/longitude, timezone, gender, language.
- **Auto-resolution:** place → lat/lon (OpenStreetMap Nominatim) and lat/lon → IANA timezone (`timezonefinder`), with full DST handling for the *historical* birth date.
- **Sidereal zodiac** (Lahiri / Chitrapaksha ayanamsa).
- **Planets** (Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, Ketu) with sign, degree, house, nakshatra, pada, nakshatra lord, retrograde flag, dignity.
- **All 20 divisional charts** D1, D2, D3, D4, D5, D6, D7, D8, D9, D10, D11, D12, D16, D20, D24, D27, D30, D40, D45, D60.
- **Vimshottari Mahadasha** with current period highlighted.
- **Detailed D1 reading** (personality, mind, soul, planet-by-planet, classical yogas).
- **Detailed D9 Navamsa reading** (inner self, spouse, dharma, gendered).
- **Combined synthesis** for every chart — conjunctions, house clusters, Pancha-Mahapurusha, Yoga-Karaka, Raja yogas, Dhana yogas, Viparita Raja yogas, Neecha-Bhanga, Kemadruma, Sun-Moon dynamic, Mangal Dosha, Kala Sarpa.
- **"Your Life — In Plain Language"** card: one short, jargon-free paragraph for each of the 20 charts.
- **13 languages:** English, Malayalam, Tamil, Kannada, Telugu, Hindi, Marathi, Gujarati, French, Spanish, Arabic (RTL), Mandarin, German.
- **Gender customisation:** husband/wife/spouse and the female-specific Jupiter-as-husband-karaka analysis.

---

## Quick local run

```powershell
cd vedic-astro-app
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn backend.main:app --port 8000
```

Open http://localhost:8000.

> Use **Python 3.13** (3.14 lacks prebuilt wheels for some scientific deps).

---

## Deploy as a public web app (free)

The app is ready for any Python host. The fastest free path is **Render.com**:

### Option A — Render.com (recommended, no credit card)

1. **Create a GitHub repo** and push this folder:
   ```powershell
   cd vedic-astro-app
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   # create an empty repo on GitHub first, then:
   git remote add origin https://github.com/<YOUR_USERNAME>/vedic-astro-app.git
   git push -u origin main
   ```

2. **Sign up at https://render.com** with your GitHub account (free, no card).

3. Click **New → Blueprint** and select your repo.
   Render will read `render.yaml` and provision the service automatically.

4. After about 3–5 minutes you'll get a public URL like
   `https://vedic-astro-app.onrender.com`.

> **Free-tier note:** Render's free service spins down after 15 minutes of
> inactivity. The first request after idle takes ~30 seconds to wake up;
> after that it's instant.

### Option B — Railway.app

1. Push the repo to GitHub (as above).
2. Sign in at https://railway.app → **New Project → Deploy from GitHub repo**.
3. Railway auto-detects the `Procfile` and deploys. Free $5/month credit.

### Option C — Fly.io (Docker)

```powershell
# install flyctl, then:
fly launch    # uses the included Dockerfile, pick a region
fly deploy
```

You get a URL like `https://vedic-astro-app.fly.dev`.

### Option D — Self-host with Docker

```powershell
docker build -t vedic-astro-app .
docker run -p 8000:8000 vedic-astro-app
```

---

## API

- `GET /healthz` — liveness probe (returns `{"status":"ok"}`).
- `GET /api/languages` — list of supported translation languages.
- `GET /api/geocode?q=Chennai,India` — `{latitude, longitude, display_name, timezone}`.
- `POST /api/chart` (JSON):
  ```json
  {
    "name": "Native",
    "date": "1990-08-15",
    "time": "14:32",
    "place": "Chennai, India",
    "timezone": "Asia/Kolkata",
    "lang": "en",
    "gender": "unspecified"
  }
  ```
  Either `place` (auto-geocoded) **or** `latitude` + `longitude` is required.
  `timezone` accepts an IANA name or a signed offset like `+5:30`.
  `lang` is one of: `en, ml, ta, kn, te, hi, mr, gu, fr, es, ar, zh-CN, de`.
  `gender` is one of: `unspecified, female, male`.

---

## Project layout

```
vedic-astro-app/
├── backend/
│   ├── astrology.py          # Sidereal positions, Lagna, Vimshottari dasha
│   ├── divisional.py         # D1–D60 varga formulas (Parashari)
│   ├── detailed_analysis.py  # Long-form D1 + D9 narrative
│   ├── synthesis.py          # Combined-effect synthesis for every chart
│   ├── varga_insights.py     # Plain-English per-varga predictions
│   ├── predictions.py        # Rule-based interpretation
│   ├── geocoding.py          # Nominatim + timezonefinder
│   ├── translate.py          # Parallel cached Google Translate wrapper
│   └── main.py               # FastAPI app + endpoints
├── frontend/
│   ├── index.html, app.js, style.css
├── requirements.txt
├── runtime.txt               # Python version pin
├── Procfile                  # Heroku/Render/Railway start command
├── render.yaml               # Render.com Blueprint
├── Dockerfile                # Docker / Fly.io / Cloud Run
├── .gitignore
└── README.md
```

---

## Notes on accuracy

- Calculations use the official **Swiss Ephemeris** (`pyswisseph`),
  accurate to a fraction of an arcsecond from 13201 BC to AD 17191.
- Ayanamsa: `SIDM_LAHIRI` (Chitrapaksha). Edit `backend/astrology.py`
  to switch to Raman, KP, Krishnamurti, etc.
- Houses: Whole-sign (Parashari standard).
- Rahu uses the **Mean Node**. Switch to `swe.TRUE_NODE` in `astrology.py`
  if your tradition prefers it.
- Predictions are deterministic, classical karaka-based interpretations —
  not divination. For full readings consult a qualified Jyotishi.
