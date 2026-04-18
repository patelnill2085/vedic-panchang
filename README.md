# 🕉 Panchang — Full Production Website
### Competing with Drik Panchang | 100% Swiss Ephemeris | No External API

---

## Features

| Feature | This App | Drik Panchang |
|---|---|---|
| Swiss Ephemeris accuracy | ✅ | ✅ |
| No external Panchang API | ✅ | ❌ |
| Tithi, Nakshatra, Yoga, Karana | ✅ | ✅ |
| Rahu Kaal, Gulika, Yamaganda | ✅ | ✅ |
| Choghadiya (Day + Night) | ✅ | ✅ |
| Abhijit, Brahma, Godhuli Muhurat | ✅ | ✅ |
| Sun/Moon sidereal positions | ✅ | ✅ |
| Monthly calendar with Tithi | ✅ | ✅ |
| Festival engine (rule-based) | ✅ | ✅ |
| 32+ Indian cities | ✅ | ✅ |
| Click any date → full Panchang | ✅ | ✅ |
| Modern clean design | ✅ ✨ | ❌ (cluttered) |
| Mobile responsive | ✅ | partial |

---

## Quick Start (2 commands)

```bash
# 1. Install dependencies
pip install pyswisseph Flask

# 2. Start the server
python app.py

# 3. Open browser
http://127.0.0.1:5000
```

---

## File Structure

```
panchang_full/
├── panchang_engine.py    # Swiss Ephemeris calculation engine
│                         #   Tithi, Nakshatra, Yoga, Karana
│                         #   Sunrise/Sunset, Moonrise/Moonset
│                         #   Rahu/Gulika/Yamaganda Kaal
│                         #   Abhijit/Brahma/Godhuli Muhurat
│                         #   Choghadiya (Day + Night)
│                         #   Sun/Moon sidereal positions
│
├── festival_engine.py    # Festival calculator (rule-based)
│                         #   100+ festival rules
│                         #   Dynamic: Ekadashi, Purnima, Amavasya
│                         #   Solar festivals: Baisakhi, Sankranti
│
├── app.py                # Flask web application
│                         #   API: /api/panchang (POST)
│                         #   API: /api/month (POST, for calendar)
│                         #   API: /api/cities (GET)
│                         #   32 Indian cities database
│
├── templates/
│   └── index.html        # Full responsive UI
│                         #   Hero: Today's Panchang
│                         #   Rise/Set times
│                         #   Kaal & Muhurat timings
│                         #   Choghadiya table (Day/Night)
│                         #   Planet positions
│                         #   Monthly AJAX calendar
│                         #   Festival cards
│
├── requirements.txt
├── setup.sh
└── README.md
```

---

## API Reference

### GET /
Returns the main web page.

### POST /api/panchang
Calculate full Panchang for a date + location.

**Request:**
```json
{
  "year": 2026,
  "month": 4,
  "day": 18,
  "city": "Mumbai"
}
```
Or with coordinates:
```json
{
  "year": 2026,
  "month": 4,
  "day": 18,
  "lat": 19.0760,
  "lon": 72.8777,
  "tz": 5.5
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "date": "18-04-2026",
    "weekday": "Saturday",
    "weekday_hi": "शनिवार",
    "hindu_month": "Vaishakha",
    "sunrise": "06:09",
    "sunset": "18:47",
    "moonrise": "22:31",
    "moonset": "09:45",
    "tithi": {"number": 1, "paksha": "Shukla", "name": "Pratipada", "ends": "10:32"},
    "nakshatra": {"number": 2, "name": "Bharani", "pada": 2, "lord": "Venus"},
    "yoga": {"number": 2, "name": "Priti", "nature": "Auspicious"},
    "karana": {"number": 1, "name": "Kimstughna", "nature": "Neutral"},
    "kaal": {
      "rahu": {"start": "09:18", "end": "10:53"},
      "gulika": {"start": "06:09", "end": "07:44"},
      "yamaganda": {"start": "14:03", "end": "15:37"}
    },
    "muhurat": {
      "brahma": {"start": "04:33", "end": "06:09"},
      "abhijit": {"start": "12:04", "end": "12:52"},
      "godhuli": {"start": "18:35", "end": "18:59"}
    },
    "choghadiya": {
      "day": [...8 periods...],
      "night": [...8 periods...]
    },
    "positions": {
      "sun": {"rashi": "Mesha", "degree": 4.32},
      "moon": {"rashi": "Mesha", "degree": 16.71}
    }
  }
}
```

### POST /api/month
Lightweight month data for calendar display.

### GET /api/cities
Returns all 32 cities with coordinates.

---

## Calculation Method

| Element | Formula |
|---|---|
| **Tithi** | `floor((Moon_long − Sun_long) / 12°)` |
| **Nakshatra** | `floor(Moon_sidereal / 13.33°)` — Lahiri ayanamsa |
| **Yoga** | `floor((Sun_sid + Moon_sid) / 13.33°)` |
| **Karana** | `floor((Moon_long − Sun_long) / 6°)` |
| **Sunrise/Sunset** | `swe.rise_trans()` |
| **Rahu/Gulika/Yamaganda** | Day ÷ 8 parts, weekday sequence |
| **Choghadiya** | Day ÷ 8 + Night ÷ 8, weekday sequence |
| **Abhijit** | ±24 min around solar noon |
| **Brahma Muhurat** | 96 min before sunrise |

---

## Extending

### Add more cities
Edit `CITIES` dict in `app.py`:
```python
"Srinagar": (34.0837, 74.7973, 5.5, "J&K"),
```

### Add more festivals
Edit `FESTIVAL_RULES` in `festival_engine.py`:
```python
(month_idx, 'S', tithi_num, "Festival Name", "Hindi Name", "type"),
```

### Add multi-language support
Add Hindi month names to `panchang_engine.py` and pass them in the API response.

---

## Phase 2 Roadmap (Future)
- [ ] Kundali / Birth Chart
- [ ] Marriage Muhurat calculator
- [ ] Nakshatra compatibility
- [ ] Multi-language: Hindi, Telugu, Tamil, Gujarati
- [ ] Annual Panchang PDF export
- [ ] Mobile app (React Native)
- [ ] Worldwide timezone support

---

*Built with Swiss Ephemeris (pyswisseph) · Lahiri Ayanamsa · Flask · Zero external API*
