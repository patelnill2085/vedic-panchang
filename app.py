"""
app.py — Panchang Web Application
===================================
Run:  python app.py
Open: http://127.0.0.1:5000
"""

from flask import Flask, render_template, request, jsonify
from datetime import date, datetime
from panchang_engine import calculate, calculate_month
from festival_engine import get_festivals_for_month

app = Flask(__name__)

# ── City Database ─────────────────────────────────────────────────────────────
CITIES = {
    "Mumbai":          (19.0760,  72.8777, 5.5, "Maharashtra"),
    "Delhi":           (28.6139,  77.2090, 5.5, "Delhi"),
    "Bangalore":       (12.9716,  77.5946, 5.5, "Karnataka"),
    "Chennai":         (13.0827,  80.2707, 5.5, "Tamil Nadu"),
    "Kolkata":         (22.5726,  88.3639, 5.5, "West Bengal"),
    "Hyderabad":       (17.3850,  78.4867, 5.5, "Telangana"),
    "Pune":            (18.5204,  73.8567, 5.5, "Maharashtra"),
    "Ahmedabad":       (23.0225,  72.5714, 5.5, "Gujarat"),
    "Surat":           (21.1702,  72.8311, 5.5, "Gujarat"),
    "Jaipur":          (26.9124,  75.7873, 5.5, "Rajasthan"),
    "Varanasi":        (25.3176,  82.9739, 5.5, "Uttar Pradesh"),
    "Lucknow":         (26.8467,  80.9462, 5.5, "Uttar Pradesh"),
    "Ujjain":          (23.1765,  75.7885, 5.5, "Madhya Pradesh"),
    "Bhopal":          (23.2599,  77.4126, 5.5, "Madhya Pradesh"),
    "Indore":          (22.7196,  75.8577, 5.5, "Madhya Pradesh"),
    "Patna":           (25.5941,  85.1376, 5.5, "Bihar"),
    "Nashik":          (19.9975,  73.7898, 5.5, "Maharashtra"),
    "Haridwar":        (29.9457,  78.1642, 5.5, "Uttarakhand"),
    "Rishikesh":       (30.0869,  78.2676, 5.5, "Uttarakhand"),
    "Tirupati":        (13.6288,  79.4192, 5.5, "Andhra Pradesh"),
    "Puri":            (19.8135,  85.8312, 5.5, "Odisha"),
    "Mathura":         (27.4924,  77.6737, 5.5, "Uttar Pradesh"),
    "Vrindavan":       (27.5794,  77.7030, 5.5, "Uttar Pradesh"),
    "Amritsar":        (31.6340,  74.8723, 5.5, "Punjab"),
    "Chandigarh":      (30.7333,  76.7794, 5.5, "Punjab"),
    "Coimbatore":      (11.0168,  76.9558, 5.5, "Tamil Nadu"),
    "Kochi":           (9.9312,   76.2673, 5.5, "Kerala"),
    "Thiruvananthapuram":(8.5241, 76.9366, 5.5, "Kerala"),
    "Nagpur":          (21.1458,  79.0882, 5.5, "Maharashtra"),
    "Visakhapatnam":   (17.6868,  83.2185, 5.5, "Andhra Pradesh"),
    "Guwahati":        (26.1445,  91.7362, 5.5, "Assam"),
    "Bhubaneswar":     (20.2961,  85.8245, 5.5, "Odisha"),
}


def _get_lat_lon_tz(data):
    city = data.get("city", "")
    if city and city in CITIES:
        lat, lon, tz, _ = CITIES[city]
    else:
        lat = float(data.get("lat", 19.0760))
        lon = float(data.get("lon", 72.8777))
        tz  = float(data.get("tz",  5.5))
    return lat, lon, tz


# ── Routes ────────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    today = date.today()
    return render_template("index.html",
                           cities=sorted(CITIES.items(), key=lambda x: x[0]),
                           today=today.strftime("%Y-%m-%d"),
                           today_display=today.strftime("%d %B %Y"))


@app.route("/api/panchang", methods=["POST"])
def api_panchang():
    data = request.get_json(force=True)
    try:
        year  = int(data["year"])
        month = int(data["month"])
        day   = int(data["day"])
        lat, lon, tz = _get_lat_lon_tz(data)
        include_chog = data.get("choghadiya", True)
        result = calculate(year, month, day, lat, lon, tz, include_chog)
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@app.route("/api/month", methods=["POST"])
def api_month():
    """Return Tithi for each day in a month (lightweight, for calendar)."""
    data = request.get_json(force=True)
    try:
        year  = int(data["year"])
        month = int(data["month"])
        lat, lon, tz = _get_lat_lon_tz(data)
        month_data  = calculate_month(year, month, lat, lon, tz)
        festival_data = get_festivals_for_month(year, month, lat, lon, tz)
        return jsonify({"success": True,
                        "month": month_data,
                        "festivals": festival_data})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@app.route("/api/cities")
def api_cities():
    result = [{"name": k, "lat": v[0], "lon": v[1], "tz": v[2], "state": v[3]}
              for k, v in sorted(CITIES.items())]
    return jsonify(result)


if __name__ == "__main__":
    # debug=False for production. PythonAnywhere ignores this and uses uWSGI,
    # but local runs (python app.py) won't expose the debug console.
    app.run(debug=False, port=5000, host="0.0.0.0")
