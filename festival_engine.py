"""
festival_engine.py — Hindu Festival Calculator
================================================
Derives festivals dynamically from Tithi, Nakshatra and solar positions.
No static date lists — everything calculated from Panchang rules.

Each festival has a "kaal" (time-of-day rule) that determines WHEN
during the day the tithi must be present:
  - 'udaya'       : at sunrise (default — most festivals)
  - 'madhyahna'   : at midday   (Akshaya Tritiya, Ram Navami, Ganesh Chaturthi…)
  - 'pradosh'     : at sunset   (Diwali, Dhanteras, Holi, Pradosh Vrat)
  - 'nishita'     : at midnight (Janmashtami, Mahashivaratri)
  - 'chandrodaya' : at moonrise (Karva Chauth, Sankashti Chaturthi)

Adhik Maas (intercalary lunar month) is detected when two consecutive
Amavasyas fall in the same solar rashi.  Annual festivals in the Adhik
month are skipped — they belong to the following Nij (real) month.
"""

import swisseph as swe

swe.set_sid_mode(swe.SIDM_LAHIRI)

# ── Annual festival rules ──────────────────────────────────────────────────────
# Format: (solar_month_idx 0-11, paksha 'S'/'K'/'A', tithi_num, name_en, name_hi, type, kaal)
# Solar month idx: 0=Chaitra(Mesha) … 11=Phalguna(Meena)
FESTIVAL_RULES = [
    # ── Chaitra (0) ──
    (0, 'S', 1,  "Ugadi / Gudi Padwa",        "उगादि / गुड़ी पड़वा", "new_year", "udaya"),
    (0, 'S', 3,  "Gangaur",                    "गणगौर",               "festival", "udaya"),
    (0, 'S', 9,  "Ram Navami",                 "राम नवमी",            "major",    "madhyahna"),
    (0, 'S', 13, "Mahavir Jayanti",            "महावीर जयंती",        "jayanti",  "udaya"),
    (0, 'S', 15, "Hanuman Jayanti",            "हनुमान जयंती",        "major",    "udaya"),
    (0, 'K', 11, "Papamochani Ekadashi",       "पापमोचनी एकादशी",    "ekadashi", "udaya"),
    # ── Vaishakha (1) ──
    (1, 'K', 11, "Varuthini Ekadashi",         "वरूथिनी एकादशी",     "ekadashi", "udaya"),
    (1, 'A', 0,  "Vaishakha Amavasya",         "वैशाख अमावस्या",     "amavasya", "udaya"),
    (1, 'S', 3,  "Akshaya Tritiya",            "अक्षय तृतीया",        "major",    "madhyahna"),
    (1, 'S', 3,  "Parashurama Jayanti",        "परशुराम जयंती",      "jayanti",  "madhyahna"),
    (1, 'S', 9,  "Sita Navami",                "सीता नवमी",           "jayanti",  "madhyahna"),
    (1, 'S', 11, "Mohini Ekadashi",            "मोहिनी एकादशी",      "ekadashi", "udaya"),
    (1, 'S', 14, "Narasimha Jayanti",          "नरसिंह जयंती",        "jayanti",  "pradosh"),
    (1, 'S', 15, "Vaishakha Purnima / Buddha Purnima", "वैशाख पूर्णिमा / बुद्ध पूर्णिमा", "purnima", "udaya"),
    # ── Jyeshtha (2) ──
    (2, 'K', 11, "Apara Ekadashi",             "अपरा एकादशी",         "ekadashi", "udaya"),
    (2, 'S', 10, "Ganga Dashami",              "गंगा दशमी",           "festival", "udaya"),
    (2, 'S', 11, "Nirjala Ekadashi",           "निर्जला एकादशी",      "ekadashi", "udaya"),
    (2, 'S', 15, "Vat Purnima",                "वट पूर्णिमा",         "purnima",  "udaya"),
    # ── Ashadha (3) ──
    (3, 'K', 11, "Yogini Ekadashi",            "योगिनी एकादशी",       "ekadashi", "udaya"),
    (3, 'S', 2,  "Jagannath Rath Yatra",       "जगन्नाथ रथ यात्रा",  "major",    "udaya"),
    (3, 'S', 11, "Devshayani Ekadashi",        "देवशयनी एकादशी",     "ekadashi", "udaya"),
    (3, 'S', 15, "Guru Purnima",               "गुरु पूर्णिमा",       "major",    "udaya"),
    # ── Shravana (4) ──
    (4, 'K', 11, "Kamika Ekadashi",            "कामिका एकादशी",       "ekadashi", "udaya"),
    (4, 'S', 3,  "Hariyali Teej",              "हरियाली तीज",         "festival", "udaya"),
    (4, 'S', 5,  "Nag Panchami",               "नाग पंचमी",           "festival", "udaya"),
    (4, 'S', 11, "Putrada Ekadashi",           "पुत्रदा एकादशी",      "ekadashi", "udaya"),
    (4, 'S', 15, "Shravana Purnima / Raksha Bandhan", "रक्षा बंधन",   "major",    "udaya"),
    # ── Bhadrapada (5) ──
    (5, 'K', 8,  "Krishna Janmashtami",        "कृष्ण जन्माष्टमी",   "major",    "nishita"),
    (5, 'S', 4,  "Ganesh Chaturthi",           "गणेश चतुर्थी",        "major",    "madhyahna"),
    (5, 'S', 11, "Parivartini Ekadashi",       "परिवर्तिनी एकादशी",  "ekadashi", "udaya"),
    # ── Ashwin (6) ──
    (6, 'S', 1,  "Shardiya Navratri Begins",  "शारदीय नवरात्रि",     "navratri", "udaya"),
    (6, 'S', 6,  "Skanda Sashti",             "स्कंद षष्ठी",          "vrat",     "udaya"),
    (6, 'S', 8,  "Durgashtami",               "दुर्गाष्टमी",          "festival", "udaya"),
    (6, 'S', 9,  "Maha Navami",               "महा नवमी",             "festival", "udaya"),
    (6, 'S', 10, "Dussehra / Vijayadashami",  "दशहरा / विजयादशमी",   "major",    "aparahna"),
    (6, 'S', 11, "Papankusha Ekadashi",       "पापांकुशा एकादशी",    "ekadashi", "udaya"),
    (6, 'S', 15, "Sharad Purnima / Kojagiri", "शरद पूर्णिमा / कोजागरी", "purnima","pradosh"),
    # ── Kartika (7) ──
    (7, 'K',  4, "Karva Chauth",              "करवा चौथ",             "festival", "chandrodaya"),
    (7, 'K', 13, "Dhanteras",                 "धनतेरस",               "major",    "pradosh"),
    (7, 'K', 14, "Narak Chaturdashi",         "नरक चतुर्दशी",         "festival", "udaya"),
    (7, 'A', 0,  "Diwali / Lakshmi Puja",     "दीपावली / लक्ष्मी पूजा", "major",  "pradosh"),
    (7, 'S', 1,  "Govardhan Puja",            "गोवर्धन पूजा",         "festival", "udaya"),
    (7, 'S', 2,  "Bhai Dooj",                 "भाई दूज",              "festival", "udaya"),
    (7, 'S', 11, "Devutthana Ekadashi",       "देवउठनी एकादशी",      "ekadashi", "udaya"),
    (7, 'S', 15, "Kartika Purnima",           "कार्तिक पूर्णिमा",    "purnima",  "udaya"),
    # ── Margashirsha (8) ──
    (8, 'S', 11, "Mokshada Ekadashi / Gita Jayanti", "मोक्षदा एकादशी / गीता जयंती", "ekadashi", "udaya"),
    # ── Magha (10) ──
    (10,'S', 5,  "Vasant Panchami",           "वसंत पञ्चमी",          "major",    "udaya"),
    (10,'S', 15, "Magha Purnima",             "माघ पूर्णिमा",          "purnima", "udaya"),
    # ── Phalguna (11) ──
    (11,'K', 14, "Mahashivaratri",            "महाशिवरात्रि",         "major",    "nishita"),
    (11,'S', 15, "Holi (Holika Dahan)",       "होली (होलिका दहन)",    "major",    "pradosh"),
]

# ── Monthly observances ───────────────────────────────────────────────────────
# Recur EVERY lunar month; no solar-month constraint.
# Format: (paksha, tithi_num, name_en, name_hi, type, kaal)
MONTHLY_RULES = [
    ('K', 4,  "Sankashti Chaturthi", "संकष्टी चतुर्थी",   "vrat",       "chandrodaya"),
    ('K', 8,  "Kalashtami",          "कालाष्टमी",         "vrat",       "udaya"),
    ('K', 11, "Krishna Ekadashi",    "कृष्ण एकादशी",      "ekadashi",   "udaya"),
    ('K', 13, "Pradosh Vrat",        "प्रदोष व्रत",       "vrat",       "pradosh"),
    ('K', 14, "Masik Shivaratri",    "मासिक शिवरात्रि",   "shivaratri", "nishita"),
    ('S', 11, "Shukla Ekadashi",     "शुक्ल एकादशी",      "ekadashi",   "udaya"),
    ('S', 13, "Pradosh Vrat",        "प्रदोष व्रत",       "vrat",       "pradosh"),
]

# Names of monthly Ekadashi rules — suppressed if a more specific named
# Ekadashi already matched the same day (e.g. "Mohini Ekadashi" beats
# "Shukla Ekadashi" on the same date).
_GENERIC_EKADASHI_NAMES = {"Krishna Ekadashi", "Shukla Ekadashi"}

# Solar festivals (fixed Gregorian dates) — dd/mm
SOLAR_FESTIVALS = [
    (13, 1,  "Lohri",              "लोहड़ी"),
    (14, 1,  "Makar Sankranti",    "मकर संक्रांति"),
    (14, 4,  "Baisakhi",           "बैसाखी"),
    (14, 4,  "Mesha Sankranti",    "मेष संक्रांति"),
    (15, 8,  "Independence Day",   "स्वतंत्रता दिवस"),
    (2,  10, "Gandhi Jayanti",     "गांधी जयंती"),
]


# ── Astronomical helpers ──────────────────────────────────────────────────────
def _calc(jd, body, flags):
    for flag in [flags, swe.FLG_MOSEPH | (flags & swe.FLG_SIDEREAL)]:
        try:
            return swe.calc_ut(jd, body, flag)[0][0]
        except Exception:
            continue
    raise RuntimeError("swe.calc_ut failed")


def _get_solar_month(jd):
    """Return solar month index 0-11 (Mesha=0 = Chaitra)."""
    sun_sid = _calc(jd, swe.SUN, swe.FLG_SWIEPH | swe.FLG_SIDEREAL)
    return int((sun_sid % 360) / 30)


def _get_tithi_info(jd):
    sun_l  = _calc(jd, swe.SUN,  swe.FLG_SWIEPH)
    moon_l = _calc(jd, swe.MOON, swe.FLG_SWIEPH)
    diff   = (moon_l - sun_l) % 360
    idx    = int(diff / 12)
    if idx < 15:
        return 'S', idx + 1
    if idx == 29:
        return 'A', 0
    return 'K', idx - 14


def _next_amavasya_jd(jd_start):
    """Return JD of the next Amavasya at or after jd_start (1-day resolution)."""
    for d in range(0, 35):
        check = jd_start + d
        paksha, _ = _get_tithi_info(check)
        if paksha == 'A':
            return check
    return jd_start  # should never hit


def _is_adhik_maas(a2_jd):
    """Adhik Maas = the lunar cycle whose two bounding Amavasyas fall in the
    same solar rashi (no Sankranti between them).

    a2_jd is the Amavasya at the END of the cycle in question.
    We look back ~31 days to find the Amavasya at the START of the cycle.
    """
    a1_jd = _next_amavasya_jd(a2_jd - 31)
    return _get_solar_month(a1_jd) == _get_solar_month(a2_jd)


def _hindu_month_for_day(ref, paksha, tnum):
    """Hindu lunar month index using Amanta convention (precise lookup).

    The month is named after the solar rashi at the NEXT AMAVASYA — the new
    moon that ends the current lunar cycle.
    """
    if paksha == 'A':
        return _get_solar_month(ref), ref
    a2 = _next_amavasya_jd(ref)
    return _get_solar_month(a2), a2


def _kaal_jd(year, month, day, lat, lon, tz, kaal):
    """Return JD at the specific kaal time on a given Gregorian day."""
    from panchang_engine import get_sunrise_sunset, get_moonrise_moonset, _jd
    if kaal == 'madhyahna':
        return _jd(year, month, day, 12, 0, 0, tz)
    if kaal == 'aparahna':
        # 3rd of 5 day-divisions, ~ middle of afternoon (2:30 PM local)
        sr, ss = get_sunrise_sunset(year, month, day, lat, lon, tz)
        if sr and ss:
            return sr + 0.6 * (ss - sr)
        return _jd(year, month, day, 14, 30, 0, tz)
    if kaal == 'brahma_muhurat':
        # ~96 minutes before sunrise (Brahma Muhurat — used for snan)
        sr, _ = get_sunrise_sunset(year, month, day, lat, lon, tz)
        return (sr - 96.0/1440.0) if sr else _jd(year, month, day, 4, 54, 0, tz)
    if kaal == 'nishita':
        return _jd(year, month, day, 24, 0, 0, tz)
    if kaal == 'pradosh':
        _, ss = get_sunrise_sunset(year, month, day, lat, lon, tz)
        return ss if ss else _jd(year, month, day, 18, 0, 0, tz)
    if kaal == 'chandrodaya':
        mr, _ = get_moonrise_moonset(year, month, day, lat, lon, tz)
        return mr if mr else _jd(year, month, day, 19, 0, 0, tz)
    # default: udaya (sunrise)
    sr, _ = get_sunrise_sunset(year, month, day, lat, lon, tz)
    return sr if sr else _jd(year, month, day, 6, 0, 0, tz)


# ── Main entry point ──────────────────────────────────────────────────────────
def _scan_amavasyas(jd_start, jd_end):
    """Pre-compute every Amavasya JD in [jd_start, jd_end].

    A 1-day stride can step OVER an Amavasya tithi when the Moon is moving
    fast (Amavasya can be as short as ~12 hours).  So we also detect a
    K → S paksha transition between consecutive samples and binary-search
    for the Amavasya inside that interval.
    """
    amavasyas = []
    jd = jd_start
    prev_paksha, _ = _get_tithi_info(jd)
    if prev_paksha == 'A':
        amavasyas.append(jd)
        jd += 28
        prev_paksha = 'S'  # we're past the Amavasya now

    while jd <= jd_end:
        paksha, _ = _get_tithi_info(jd)

        if paksha == 'A':
            amavasyas.append(jd)
            prev_paksha = paksha
            jd += 28
            continue

        # Amavasya skipped: detect Krishna → Shukla transition between samples
        if prev_paksha == 'K' and paksha == 'S':
            lo, hi = jd - 1, jd
            mid = jd
            for _ in range(25):  # ~ 1/2^25 day = sub-second precision
                mid = (lo + hi) / 2
                p_mid, _ = _get_tithi_info(mid)
                if p_mid == 'A':
                    break
                if p_mid == 'K':
                    lo = mid
                else:
                    hi = mid
            amavasyas.append(mid)
            prev_paksha = 'S'
            jd += 28
            continue

        prev_paksha = paksha
        jd += 1

    return amavasyas


def get_festivals_for_month(year, month, lat=23.0, lon=80.0, tz=5.5):
    """Return {day: [festival, …]} for a given Gregorian month.

    Annual festivals match against the tithi at their specific kaal time
    AND skip Adhik Maas cycles.  Monthly observances (Pradosh, Sankashti,
    Masik Shivaratri, Kalashtami) appear every lunar month regardless.
    """
    import calendar as cal
    from panchang_engine import _jd

    days = cal.monthrange(year, month)[1]
    festivals: dict = {}

    used_kaals = {r[6] for r in FESTIVAL_RULES} | {r[5] for r in MONTHLY_RULES}

    # Pre-compute every Amavasya from ~35 days before to ~70 days after the
    # month.  +70 ensures the Adhik-Maas check (which needs the NEXT Amavasya
    # after the cycle-end) always has data when an Adhik cycle ends near the
    # end of the requested month.
    scan_start = _jd(year, month, 1, 0, 0, 0, tz) - 35
    scan_end   = _jd(year, month, days, 23, 0, 0, tz) + 70
    amavasyas  = _scan_amavasyas(scan_start, scan_end)
    am_sol     = [_get_solar_month(a) for a in amavasyas]
    am_adhik   = [(i > 0 and am_sol[i-1] == am_sol[i]) for i in range(len(amavasyas))]

    def lookup_next_amavasya(jd):
        for i, a in enumerate(amavasyas):
            if a >= jd:
                return i
        return len(amavasyas) - 1

    for day in range(1, days + 1):
        # Pre-compute (paksha, tnum, sol_month, adhik_flag) at each kaal.
        #
        # Festival rules use the PURNIMANTA convention (the lunar month is
        # named after the Purnima that ends the cycle).  Drik Panchang and
        # most North Indian festivals follow this.  In our Amanta engine:
        #   • Shukla paksha + Shukla Purnima: Amanta name == Purnimanta name
        #   • Krishna paksha + Amavasya     : Purnimanta = Amanta + 1 (mod 12)
        # So we shift Krishna/Amavasya solar months by +1 to match the rules.
        cache: dict = {}
        for kaal in used_kaals:
            jd = _kaal_jd(year, month, day, lat, lon, tz, kaal)
            paksha, tnum = _get_tithi_info(jd)
            if paksha == 'A':
                idx = lookup_next_amavasya(jd - 0.5)
                amanta_sol = am_sol[idx]
                adhik = am_adhik[idx]
            else:
                idx = lookup_next_amavasya(jd)
                amanta_sol = am_sol[idx]
                adhik = am_adhik[idx]
            # Purnimanta shift for Krishna + Amavasya
            sol_month = (amanta_sol + 1) % 12 if paksha in ('K', 'A') else amanta_sol
            cache[kaal] = (paksha, tnum, sol_month, adhik)

        day_festivals = []
        matched_named_ekadashi = False

        # Annual festival rules (skip Adhik Maas)
        for rm, rp, rt, name, name_hi, ftype, kaal in FESTIVAL_RULES:
            paksha, tnum, sol_month, adhik = cache[kaal]
            if adhik:
                continue
            if rm == sol_month and rp == paksha and rt == tnum:
                day_festivals.append({"name": name, "name_hi": name_hi, "type": ftype})
                if ftype == "ekadashi":
                    matched_named_ekadashi = True

        # Monthly observances (every lunar month, including Adhik)
        for rp, rt, name, name_hi, ftype, kaal in MONTHLY_RULES:
            paksha, tnum, _, _ = cache[kaal]
            if rp == paksha and rt == tnum:
                # Suppress generic Ekadashi if a named one already matched today
                if name in _GENERIC_EKADASHI_NAMES and matched_named_ekadashi:
                    continue
                day_festivals.append({"name": name, "name_hi": name_hi, "type": ftype})

        # Solar festivals (fixed Gregorian dates)
        for sd, sm, sname, sname_hi in SOLAR_FESTIVALS:
            if sd == day and sm == month:
                day_festivals.append({"name": sname, "name_hi": sname_hi, "type": "solar"})

        if day_festivals:
            festivals[day] = day_festivals

    # Within-month dedup: if the same festival qualifies on consecutive days
    # due to Tithi Vriddhi, keep only the first occurrence.
    seen_names: set = set()
    deduped: dict = {}
    for d in sorted(festivals.keys()):
        unique = [f for f in festivals[d] if f["name"] not in seen_names]
        seen_names.update(f["name"] for f in unique)
        if unique:
            deduped[d] = unique
    return deduped
