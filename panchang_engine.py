"""
panchang_engine.py — Complete Panchang Calculation Engine
==========================================================
100% Swiss Ephemeris based. No external API.
Calculates: Tithi, Nakshatra, Yoga, Karana, Var,
            Sunrise/Sunset, Moonrise/Moonset,
            Rahu Kaal, Gulika, Yamaganda, Abhijit,
            Brahma Muhurat, Godhuli, Choghadiya (Day+Night)
"""

import swisseph as swe
from datetime import datetime, timedelta
import math

# ── Ayanamsa ──────────────────────────────────────────────────────────────────
swe.set_sid_mode(swe.SIDM_LAHIRI)

# ── Tables ────────────────────────────────────────────────────────────────────
TITHI_NAMES = [
    "Pratipada","Dwitiya","Tritiya","Chaturthi","Panchami",
    "Shashthi","Saptami","Ashtami","Navami","Dashami",
    "Ekadashi","Dwadashi","Trayodashi","Chaturdashi","Purnima",
    "Pratipada","Dwitiya","Tritiya","Chaturthi","Panchami",
    "Shashthi","Saptami","Ashtami","Navami","Dashami",
    "Ekadashi","Dwadashi","Trayodashi","Chaturdashi","Amavasya",
]
TITHI_NAMES_HI = [
    "प्रतिपदा","द्वितीया","तृतीया","चतुर्थी","पञ्चमी",
    "षष्ठी","सप्तमी","अष्टमी","नवमी","दशमी",
    "एकादशी","द्वादशी","त्रयोदशी","चतुर्दशी","पूर्णिमा",
    "प्रतिपदा","द्वितीया","तृतीया","चतुर्थी","पञ्चमी",
    "षष्ठी","सप्तमी","अष्टमी","नवमी","दशमी",
    "एकादशी","द्वादशी","त्रयोदशी","चतुर्दशी","अमावस्या",
]
NAKSHATRA_NAMES = [
    "Ashwini","Bharani","Krittika","Rohini","Mrigashira","Ardra",
    "Punarvasu","Pushya","Ashlesha","Magha","Purva Phalguni","Uttara Phalguni",
    "Hasta","Chitra","Swati","Vishakha","Anuradha","Jyeshtha",
    "Mula","Purva Ashadha","Uttara Ashadha","Shravana","Dhanishta","Shatabhisha",
    "Purva Bhadrapada","Uttara Bhadrapada","Revati",
]
NAKSHATRA_NAMES_HI = [
    "अश्विनी","भरणी","कृत्तिका","रोहिणी","मृगशिरा","आर्द्रा",
    "पुनर्वसु","पुष्य","आश्लेषा","मघा","पूर्व फाल्गुनी","उत्तर फाल्गुनी",
    "हस्त","चित्रा","स्वाती","विशाखा","अनुराधा","ज्येष्ठा",
    "मूल","पूर्व आषाढ़","उत्तर आषाढ़","श्रवण","धनिष्ठा","शतभिषा",
    "पूर्व भाद्रपदा","उत्तर भाद्रपदा","रेवती",
]
NAKSHATRA_LORDS = [
    "Ketu","Venus","Sun","Moon","Mars","Rahu",
    "Jupiter","Saturn","Mercury","Ketu","Venus","Sun",
    "Moon","Mars","Rahu","Jupiter","Saturn","Mercury",
    "Ketu","Venus","Sun","Moon","Mars","Rahu",
    "Jupiter","Saturn","Mercury",
]
YOGA_NAMES = [
    "Vishkambha","Priti","Ayushman","Saubhagya","Shobhana",
    "Atiganda","Sukarma","Dhriti","Shula","Ganda",
    "Vriddhi","Dhruva","Vyaghata","Harshana","Vajra",
    "Siddhi","Vyatipata","Variyan","Parigha","Shiva",
    "Siddha","Sadhya","Shubha","Shukla","Brahma",
    "Indra","Vaidhriti",
]
YOGA_NATURE = [
    "Inauspicious","Auspicious","Auspicious","Auspicious","Auspicious",
    "Inauspicious","Auspicious","Auspicious","Inauspicious","Inauspicious",
    "Auspicious","Auspicious","Inauspicious","Auspicious","Inauspicious",
    "Auspicious","Inauspicious","Auspicious","Inauspicious","Auspicious",
    "Auspicious","Auspicious","Auspicious","Auspicious","Auspicious",
    "Auspicious","Inauspicious",
]
MOVABLE_KARANAS = ["Bava","Balava","Kaulava","Taitila","Gara","Vanija","Vishti"]
FIXED_KARANAS   = {0:"Kimstughna", 57:"Shakuni", 58:"Chatushpada", 59:"Naga"}
KARANA_NATURE   = {
    "Bava":"Auspicious","Balava":"Auspicious","Kaulava":"Auspicious",
    "Taitila":"Auspicious","Gara":"Auspicious","Vanija":"Auspicious",
    "Vishti":"Inauspicious","Kimstughna":"Neutral",
    "Shakuni":"Neutral","Chatushpada":"Neutral","Naga":"Neutral",
}
WEEKDAY_NAMES    = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
WEEKDAY_NAMES_HI = ["सोमवार","मंगलवार","बुधवार","गुरुवार","शुक्रवार","शनिवार","रविवार"]
WEEKDAY_LORDS    = ["Moon","Mars","Mercury","Jupiter","Venus","Saturn","Sun"]

# Kaal day-part indices (0-indexed, 8 parts) — Mon=0 … Sun=6
RAHU_PARTS   = [1, 6, 4, 5, 3, 2, 7]
GULIKA_PARTS = [5, 4, 3, 2, 1, 0, 6]
YAMAG_PARTS  = [3, 2, 1, 0, 6, 5, 4]

# Choghadiya — day sequence, Sunday=6 (weekday index)
CHOGHADIYA_DAY = {
    6: ["Udveg","Char","Labh","Amrit","Kaal","Shubh","Rog","Udveg"],
    0: ["Amrit","Kaal","Shubh","Rog","Udveg","Char","Labh","Amrit"],
    1: ["Rog","Udveg","Char","Labh","Amrit","Kaal","Shubh","Rog"],
    2: ["Labh","Amrit","Kaal","Shubh","Rog","Udveg","Char","Labh"],
    3: ["Shubh","Rog","Udveg","Char","Labh","Amrit","Kaal","Shubh"],
    4: ["Char","Labh","Amrit","Kaal","Shubh","Rog","Udveg","Char"],
    5: ["Kaal","Shubh","Rog","Udveg","Char","Labh","Amrit","Kaal"],
}
CHOGHADIYA_NIGHT = {
    6: ["Shubh","Amrit","Char","Rog","Kaal","Labh","Udveg","Shubh"],
    0: ["Char","Rog","Kaal","Labh","Udveg","Shubh","Amrit","Char"],
    1: ["Kaal","Labh","Udveg","Shubh","Amrit","Char","Rog","Kaal"],
    2: ["Udveg","Shubh","Amrit","Char","Rog","Kaal","Labh","Udveg"],
    3: ["Amrit","Char","Rog","Kaal","Labh","Udveg","Shubh","Amrit"],
    4: ["Rog","Kaal","Labh","Udveg","Shubh","Amrit","Char","Rog"],
    5: ["Labh","Udveg","Shubh","Amrit","Char","Rog","Kaal","Labh"],
}
CHOGHADIYA_NATURE = {
    "Amrit":"Very Auspicious","Shubh":"Auspicious","Labh":"Auspicious",
    "Char":"Neutral","Udveg":"Inauspicious","Rog":"Inauspicious","Kaal":"Inauspicious",
}

HINDU_MONTHS = [
    "Chaitra","Vaishakha","Jyeshtha","Ashadha",
    "Shravana","Bhadrapada","Ashwin","Kartika",
    "Margashirsha","Pausha","Magha","Phalguna"
]
HINDU_MONTHS_HI = [
    "चैत्र","वैशाख","ज्येष्ठ","आषाढ़",
    "श्रावण","भाद्रपद","आश्विन","कार्तिक",
    "मार्गशीर्ष","पौष","माघ","फाल्गुन"
]

# ── Helpers ───────────────────────────────────────────────────────────────────
def _jd(year, month, day, hour=12, minute=0, second=0, tz=5.5):
    ut = hour + minute/60.0 + second/3600.0 - tz
    return swe.julday(year, month, day, ut)

def _hms(jd, tz=5.5):
    _, _, _, h_ut = swe.revjul(jd)
    h = (h_ut + tz) % 24
    m = (h - int(h)) * 60
    s = (m - int(m)) * 60
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d}"

def _hm(jd, tz=5.5):
    _, _, _, h_ut = swe.revjul(jd)
    h = (h_ut + tz) % 24
    m = (h - int(h)) * 60
    return f"{int(h):02d}:{int(m):02d}"

def _lon(jd, body, sidereal=False):
    sid_flag = swe.FLG_SIDEREAL if sidereal else 0
    for flag in [swe.FLG_SWIEPH | sid_flag, swe.FLG_MOSEPH | sid_flag]:
        try:
            return swe.calc_ut(jd, body, flag)[0][0]
        except Exception:
            continue
    raise RuntimeError("swe.calc_ut failed")

# Use integer constants — swe.CALC_RISE may not exist in all pyswisseph builds
_SE_RISE = 1
_SE_SET  = 2

def _rise_set(jd_start, body, geo, calc_type):
    # Signature (new pyswisseph): rise_trans(tjdut, body, rsmi, geopos, atpress, attemp, flags)
    for flag in [swe.FLG_SWIEPH, swe.FLG_MOSEPH, 0]:
        try:
            result = swe.rise_trans(jd_start, body, calc_type, geo, 1013.25, 15.0, flag)
            jd_val = result[1][0]
            if jd_val and jd_val > 0:
                return jd_val
        except Exception:
            continue
    return None

def _part(sr, ss, idx):
    if sr is None or ss is None:
        return None, None
    part = (ss - sr) / 8.0
    return sr + idx * part, sr + (idx + 1) * part

# ── Core Calculations ─────────────────────────────────────────────────────────
def get_sunrise_sunset(year, month, day, lat, lon, tz):
    jd0 = _jd(year, month, day, 0, 0, 0, tz)
    geo = (lon, lat, 0.0)
    sr = _rise_set(jd0, swe.SUN, geo, _SE_RISE)
    ss = _rise_set(jd0, swe.SUN, geo, _SE_SET)
    return sr, ss

def get_moonrise_moonset(year, month, day, lat, lon, tz):
    jd0 = _jd(year, month, day, 0, 0, 0, tz)
    geo = (lon, lat, 0.0)
    mr = _rise_set(jd0, swe.MOON, geo, _SE_RISE)
    ms = _rise_set(jd0, swe.MOON, geo, _SE_SET)
    return mr, ms

def get_tithi(jd):
    diff = (_lon(jd, swe.MOON) - _lon(jd, swe.SUN)) % 360
    idx  = int(diff / 12)
    pct  = (diff % 12) / 12 * 100
    paksha = "Shukla" if idx < 15 else "Krishna"
    return {
        "number": idx + 1,
        "paksha": paksha,
        "paksha_hi": "शुक्ल" if paksha=="Shukla" else "कृष्ण",
        "name": TITHI_NAMES[idx],
        "name_hi": TITHI_NAMES_HI[idx],
        "percent": round(pct, 1),
    }

def get_nakshatra(jd):
    moon_sid = _lon(jd, swe.MOON, sidereal=True) % 360
    size = 360.0 / 27.0
    idx  = int(moon_sid / size)
    pada = int((moon_sid % size) / (size / 4.0)) + 1
    deg_in = round(moon_sid % size, 2)
    return {
        "number": idx + 1,
        "name": NAKSHATRA_NAMES[idx],
        "name_hi": NAKSHATRA_NAMES_HI[idx],
        "lord": NAKSHATRA_LORDS[idx],
        "pada": pada,
        "degree": deg_in,
    }

def get_yoga(jd):
    total = (_lon(jd, swe.SUN, True) + _lon(jd, swe.MOON, True)) % 360
    idx   = int(total / (360.0/27.0))
    return {
        "number": idx + 1,
        "name": YOGA_NAMES[idx],
        "nature": YOGA_NATURE[idx],
    }

def get_karana(jd):
    diff = (_lon(jd, swe.MOON) - _lon(jd, swe.SUN)) % 360
    idx  = int(diff / 6.0)
    name = FIXED_KARANAS.get(idx, MOVABLE_KARANAS[(idx - 1) % 7])
    return {
        "number": idx + 1,
        "name": name,
        "nature": KARANA_NATURE.get(name, "Neutral"),
    }

def get_kaal_times(sr_jd, ss_jd, weekday, tz):
    def fmt(jd_pair):
        if jd_pair[0] is None or jd_pair[1] is None:
            return {"start": "--", "end": "--"}
        return {"start": _hm(jd_pair[0], tz), "end": _hm(jd_pair[1], tz),
                "start_jd": jd_pair[0], "end_jd": jd_pair[1]}
    return {
        "rahu":      fmt(_part(sr_jd, ss_jd, RAHU_PARTS[weekday])),
        "gulika":    fmt(_part(sr_jd, ss_jd, GULIKA_PARTS[weekday])),
        "yamaganda": fmt(_part(sr_jd, ss_jd, YAMAG_PARTS[weekday])),
    }

def get_muhurat(sr_jd, ss_jd, tz):
    if sr_jd is None or ss_jd is None:
        empty = {"start": "--", "end": "--"}
        return {"brahma": empty, "abhijit": empty, "godhuli": empty}
    brahma_end   = sr_jd
    brahma_start = sr_jd - (96.0 / 1440.0)
    noon         = (sr_jd + ss_jd) / 2.0
    abh_span     = 24.0 / 1440.0
    god_span     = 24.0 / 1440.0
    return {
        "brahma":  {"start": _hm(brahma_start, tz), "end": _hm(brahma_end, tz)},
        "abhijit": {"start": _hm(noon - abh_span/2, tz), "end": _hm(noon + abh_span/2, tz)},
        "godhuli": {"start": _hm(ss_jd - god_span/2, tz), "end": _hm(ss_jd + god_span/2, tz)},
    }

def get_choghadiya(sr_jd, ss_jd, sr_next_jd, weekday, tz):
    if not all([sr_jd, ss_jd, sr_next_jd]):
        return {"day": [], "night": []}
    day_seqs   = CHOGHADIYA_DAY[weekday]
    night_seqs = CHOGHADIYA_NIGHT[weekday]
    day_part   = (ss_jd - sr_jd) / 8.0
    night_part = (sr_next_jd - ss_jd) / 8.0

    day_chog = []
    for i, name in enumerate(day_seqs):
        s = sr_jd + i * day_part
        e = s + day_part
        day_chog.append({
            "name": name, "nature": CHOGHADIYA_NATURE[name],
            "start": _hm(s, tz), "end": _hm(e, tz)
        })
    night_chog = []
    for i, name in enumerate(night_seqs):
        s = ss_jd + i * night_part
        e = s + night_part
        night_chog.append({
            "name": name, "nature": CHOGHADIYA_NATURE[name],
            "start": _hm(s, tz), "end": _hm(e, tz)
        })
    return {"day": day_chog, "night": night_chog}

def get_sun_moon_positions(jd):
    sun_sid  = _lon(jd, swe.SUN, sidereal=True) % 360
    moon_sid = _lon(jd, swe.MOON, sidereal=True) % 360
    rashi_names = ["Mesha","Vrishabha","Mithuna","Karka",
                   "Simha","Kanya","Tula","Vrishchika",
                   "Dhanu","Makara","Kumbha","Meena"]
    sun_rashi  = rashi_names[int(sun_sid / 30)]
    moon_rashi = rashi_names[int(moon_sid / 30)]
    return {
        "sun":  {"longitude": round(sun_sid, 4),  "rashi": sun_rashi,  "degree": round(sun_sid % 30, 2)},
        "moon": {"longitude": round(moon_sid, 4), "rashi": moon_rashi, "degree": round(moon_sid % 30, 2)},
    }

def get_hindu_month(jd, paksha_letter='S'):
    """Hindu lunar month using PURNIMANTA convention (matches Drik Panchang).

    Looks up the next Amavasya, applies +1 shift for Krishna paksha and
    Amavasya days (because Purnimanta name = Amanta + 1 mod 12 for K/A),
    and labels Adhik Maas after the *next* Nij month.
    """
    from festival_engine import _scan_amavasyas, _get_solar_month
    # Scan window: ~35 days back to ~70 days ahead so we can both find the
    # cycle-end Amavasya and the next-Nij Amavasya for Adhik naming.
    amavasyas = _scan_amavasyas(jd - 35, jd + 70)
    if not amavasyas:
        # Fallback to plain solar month
        idx = int((_lon(jd, swe.SUN, sidereal=True) % 360) / 30)
        return HINDU_MONTHS[idx], HINDU_MONTHS_HI[idx]

    am_sol   = [_get_solar_month(a) for a in amavasyas]
    am_adhik = [(i > 0 and am_sol[i-1] == am_sol[i]) for i in range(len(amavasyas))]

    ref = jd - 0.5 if paksha_letter == 'A' else jd
    for i, a in enumerate(amavasyas):
        if a >= ref:
            if am_adhik[i] and i + 1 < len(amavasyas):
                base = am_sol[i + 1]
            else:
                base = am_sol[i]
            if paksha_letter in ('K', 'A'):
                base = (base + 1) % 12
            prefix_en = "Adhik " if am_adhik[i] else ""
            prefix_hi = "अधिक "  if am_adhik[i] else ""
            return prefix_en + HINDU_MONTHS[base], prefix_hi + HINDU_MONTHS_HI[base]

    idx = int((_lon(jd, swe.SUN, sidereal=True) % 360) / 30)
    return HINDU_MONTHS[idx], HINDU_MONTHS_HI[idx]

def get_tithi_end_time(jd_ref, tz):
    """Find when the current Tithi ends (next 12° increment)."""
    sun_l  = _lon(jd_ref, swe.SUN)
    moon_l = _lon(jd_ref, swe.MOON)
    diff   = (moon_l - sun_l) % 360
    next_boundary = (int(diff / 12) + 1) * 12.0
    # Search forward (Moon moves ~0.5°/hr, so max ~24 hrs)
    for minutes in range(1, 1500, 5):
        jd_check = jd_ref + minutes / 1440.0
        d2 = (_lon(jd_check, swe.MOON) - _lon(jd_check, swe.SUN)) % 360
        if d2 >= next_boundary or (next_boundary >= 360 and d2 < 12):
            return _hm(jd_check, tz)
    return "--"

# ── Master Calculate ──────────────────────────────────────────────────────────
def calculate(year, month, day, lat, lon, tz=5.5, include_choghadiya=True):
    weekday = datetime(year, month, day).weekday()  # Mon=0, Sun=6

    sr_jd, ss_jd = get_sunrise_sunset(year, month, day, lat, lon, tz)
    mr_jd, ms_jd = get_moonrise_moonset(year, month, day, lat, lon, tz)

    # Next day sunrise for night choghadiya
    dt_next = datetime(year, month, day) + timedelta(days=1)
    sr_next_jd, _ = get_sunrise_sunset(dt_next.year, dt_next.month, dt_next.day, lat, lon, tz)

    # Use sunrise as Panchang reference
    ref = sr_jd if sr_jd else _jd(year, month, day, 6, 0, 0, tz)

    tithi     = get_tithi(ref)
    nakshatra = get_nakshatra(ref)
    yoga      = get_yoga(ref)
    karana    = get_karana(ref)
    kaal      = get_kaal_times(sr_jd, ss_jd, weekday, tz)
    muhurat   = get_muhurat(sr_jd, ss_jd, tz)
    positions = get_sun_moon_positions(ref)
    paksha_letter = "A" if tithi["name"] == "Amavasya" else tithi["paksha"][0]
    hmonth, hmonth_hi = get_hindu_month(ref, paksha_letter)

    tithi["ends"] = get_tithi_end_time(ref, tz)

    result = {
        "date":      f"{day:02d}-{month:02d}-{year}",
        "weekday":   WEEKDAY_NAMES[weekday],
        "weekday_hi":WEEKDAY_NAMES_HI[weekday],
        "weekday_lord": WEEKDAY_LORDS[weekday],
        "hindu_month": hmonth,
        "hindu_month_hi": hmonth_hi,
        "location":  {"lat": lat, "lon": lon, "tz": tz},
        "sunrise":   _hm(sr_jd, tz)  if sr_jd else "--",
        "sunset":    _hm(ss_jd, tz)  if ss_jd else "--",
        "moonrise":  _hm(mr_jd, tz)  if mr_jd else "--",
        "moonset":   _hm(ms_jd, tz)  if ms_jd else "--",
        "tithi":     tithi,
        "nakshatra": nakshatra,
        "yoga":      yoga,
        "karana":    karana,
        "kaal":      kaal,
        "muhurat":   muhurat,
        "positions": positions,
    }

    if include_choghadiya and sr_jd and ss_jd and sr_next_jd:
        result["choghadiya"] = get_choghadiya(sr_jd, ss_jd, sr_next_jd, weekday, tz)

    return result

# ── Month Calculation (for Calendar) ─────────────────────────────────────────
def calculate_month(year, month, lat, lon, tz=5.5):
    """Light version for calendar grid — Tithi + Hindu lunar month per day.

    Hindu month uses the Amanta convention: named after the solar rashi at
    the next Amavasya (the new moon that ends the current lunar cycle).
    """
    import calendar
    from festival_engine import _scan_amavasyas, _get_solar_month

    days_in_month = calendar.monthrange(year, month)[1]

    # Pre-compute Amavasyas spanning the month for fast lookup.
    # +70 days at the end so an Adhik cycle near month-end can still see
    # the *following* Nij Amavasya needed to derive the Adhik's name.
    scan_start = _jd(year, month, 1, 0, 0, 0, tz) - 35
    scan_end   = _jd(year, month, days_in_month, 23, 0, 0, tz) + 70
    amavasyas  = _scan_amavasyas(scan_start, scan_end)
    am_sol     = [_get_solar_month(a) for a in amavasyas]
    am_adhik   = [(i > 0 and am_sol[i-1] == am_sol[i]) for i in range(len(amavasyas))]

    def hindu_month_at(jd, paksha):
        # PURNIMANTA convention (matches Drik Panchang display):
        #   • Shukla paksha + Shukla Purnima : same as Amanta cycle name
        #   • Krishna paksha + Amavasya      : Purnimanta = Amanta + 1 (mod 12)
        # An Adhik (intercalary) month is named after the NEXT Nij month.
        # E.g. May 17–Jun 15 2026 = "Adhik Jyeshtha" (precedes Nij Jyeshtha).
        ref = jd - 0.5 if paksha == 'A' else jd
        for i, a in enumerate(amavasyas):
            if a >= ref:
                if am_adhik[i] and i + 1 < len(amavasyas):
                    base = am_sol[i + 1]
                else:
                    base = am_sol[i]
                if paksha in ('K', 'A'):
                    base = (base + 1) % 12
                prefix_en = "Adhik " if am_adhik[i] else ""
                prefix_hi = "अधिक "  if am_adhik[i] else ""
                return prefix_en + HINDU_MONTHS[base], prefix_hi + HINDU_MONTHS_HI[base]
        return "", ""

    result = {}
    for day in range(1, days_in_month + 1):
        try:
            sr, _ = get_sunrise_sunset(year, month, day, lat, lon, tz)
            ref = sr if sr else _jd(year, month, day, 6, 0, 0, tz)
            t = get_tithi(ref)
            paksha_letter = "A" if t["name"] == "Amavasya" else t["paksha"][0]
            hm, hm_hi = hindu_month_at(ref, paksha_letter)
            result[day] = {
                "tithi": t["name"],
                "paksha": paksha_letter,        # S, K or A
                "tithi_num": t["number"],
                "hindu_month": hm,
                "hindu_month_hi": hm_hi,
            }
        except Exception:
            result[day] = {"tithi": "—", "paksha": "S", "tithi_num": 0,
                           "hindu_month": "", "hindu_month_hi": ""}
    return result