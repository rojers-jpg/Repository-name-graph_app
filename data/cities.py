"""Data kota besar dunia + jaringan rute. Jarak dihitung otomatis (rumus Haversine, km, jarak lurus di permukaan bumi)."""
import math
import pandas as pd

_CITY_DATA = [
    # Asia
    ("Jakarta", -6.2088, 106.8456), ("Singapore", 1.3521, 103.8198),
    ("Kuala Lumpur", 3.1390, 101.6869), ("Bangkok", 13.7563, 100.5018),
    ("Hanoi", 21.0285, 105.8542), ("Manila", 14.5995, 120.9842),
    ("Hong Kong", 22.3193, 114.1694), ("Shanghai", 31.2304, 121.4737),
    ("Beijing", 39.9042, 116.4074), ("Seoul", 37.5665, 126.9780),
    ("Tokyo", 35.6762, 139.6503), ("Mumbai", 19.0760, 72.8777),
    ("Delhi", 28.6139, 77.2090),
    # Timur Tengah & Eropa
    ("Dubai", 25.2048, 55.2708), ("Istanbul", 41.0082, 28.9784),
    ("Moscow", 55.7558, 37.6173), ("London", 51.5074, -0.1278),
    ("Paris", 48.8566, 2.3522), ("Frankfurt", 50.1109, 8.6821),
    ("Madrid", 40.4168, -3.7038), ("Rome", 41.9028, 12.4964),
    ("Reykjavik", 64.1466, -21.9426),
    # Afrika
    ("Cairo", 30.0444, 31.2357), ("Nairobi", -1.2921, 36.8219),
    ("Johannesburg", -26.2041, 28.0473), ("Lagos", 6.5244, 3.3792),
    # Oseania
    ("Sydney", -33.8688, 151.2093), ("Auckland", -36.8485, 174.7633),
    ("Honolulu", 21.3069, -157.8583),
    # Amerika
    ("Vancouver", 49.2827, -123.1207), ("San Francisco", 37.7749, -122.4194),
    ("Los Angeles", 34.0522, -118.2437), ("Chicago", 41.8781, -87.6298),
    ("Toronto", 43.6532, -79.3832), ("New York", 40.7128, -74.0060),
    ("Mexico City", 19.4326, -99.1332), ("Bogota", 4.7110, -74.0721),
    ("Lima", -12.0464, -77.0428), ("Sao Paulo", -23.5505, -46.6333),
    ("Buenos Aires", -34.6037, -58.3816), ("Santiago", -33.4489, -70.6693),
]

# Pasangan kota yang terhubung langsung (rute). Jaraknya dihitung otomatis.
_LINKS = [
    # Asia Tenggara & Asia Timur
    ("Jakarta", "Singapore"), ("Jakarta", "Kuala Lumpur"), ("Singapore", "Kuala Lumpur"),
    ("Singapore", "Bangkok"), ("Kuala Lumpur", "Bangkok"), ("Bangkok", "Hanoi"),
    ("Bangkok", "Hong Kong"), ("Hanoi", "Hong Kong"), ("Singapore", "Hong Kong"),
    ("Singapore", "Manila"), ("Manila", "Hong Kong"), ("Hong Kong", "Shanghai"),
    ("Shanghai", "Beijing"), ("Shanghai", "Seoul"), ("Beijing", "Seoul"),
    ("Seoul", "Tokyo"), ("Shanghai", "Tokyo"), ("Hong Kong", "Tokyo"), ("Manila", "Tokyo"),
    # Asia Selatan & Timur Tengah
    ("Singapore", "Mumbai"), ("Singapore", "Delhi"), ("Mumbai", "Delhi"),
    ("Mumbai", "Dubai"), ("Delhi", "Dubai"), ("Beijing", "Moscow"), ("Delhi", "Moscow"),
    # Timur Tengah, Eropa, Afrika
    ("Dubai", "Istanbul"), ("Dubai", "Cairo"), ("Dubai", "Nairobi"), ("Dubai", "London"),
    ("Dubai", "Frankfurt"), ("Dubai", "Johannesburg"), ("Istanbul", "Moscow"),
    ("Istanbul", "Frankfurt"), ("Istanbul", "Rome"), ("Istanbul", "Cairo"),
    ("Moscow", "Frankfurt"), ("London", "Paris"), ("London", "Frankfurt"),
    ("London", "Madrid"), ("Paris", "Frankfurt"), ("Paris", "Madrid"), ("Paris", "Rome"),
    ("Frankfurt", "Rome"), ("Madrid", "Rome"), ("Cairo", "Rome"), ("Cairo", "Nairobi"),
    ("Nairobi", "Johannesburg"), ("Lagos", "Nairobi"), ("Lagos", "Johannesburg"),
    ("Lagos", "Paris"), ("Lagos", "London"), ("London", "Reykjavik"),
    # Oseania
    ("Singapore", "Sydney"), ("Jakarta", "Sydney"), ("Sydney", "Auckland"),
    ("Sydney", "Los Angeles"), ("Auckland", "Los Angeles"), ("Honolulu", "Los Angeles"),
    ("Honolulu", "San Francisco"), ("Honolulu", "Tokyo"), ("Sydney", "Honolulu"),
    # Pasifik utara & Amerika Utara
    ("Tokyo", "San Francisco"), ("Tokyo", "Vancouver"), ("Seoul", "Los Angeles"),
    ("Vancouver", "San Francisco"), ("Vancouver", "Toronto"), ("San Francisco", "Los Angeles"),
    ("San Francisco", "Chicago"), ("Los Angeles", "Chicago"), ("Los Angeles", "New York"),
    ("Los Angeles", "Mexico City"), ("Chicago", "New York"), ("Chicago", "Toronto"),
    ("Toronto", "New York"), ("Mexico City", "New York"), ("Mexico City", "Chicago"),
    # Amerika Tengah & Selatan
    ("Mexico City", "Bogota"), ("Bogota", "Lima"), ("Bogota", "New York"),
    ("Lima", "Santiago"), ("Lima", "Sao Paulo"), ("Santiago", "Buenos Aires"),
    ("Buenos Aires", "Sao Paulo"), ("Bogota", "Sao Paulo"),
    # Antar benua lewat Atlantik
    ("New York", "London"), ("New York", "Paris"), ("New York", "Madrid"),
    ("Toronto", "London"), ("Chicago", "London"), ("Chicago", "Frankfurt"),
    ("New York", "Reykjavik"), ("Sao Paulo", "Madrid"), ("Buenos Aires", "Madrid"),
    ("Sao Paulo", "Johannesburg"), ("Sao Paulo", "Lagos"),
]


def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


CITIES = pd.DataFrame(_CITY_DATA, columns=["Kota", "Lat", "Lon"])

_pos = {k: (la, lo) for k, la, lo in _CITY_DATA}
ROADS = pd.DataFrame(
    [(a, b, round(haversine_km(*_pos[a], *_pos[b]))) for a, b in _LINKS],
    columns=["Dari", "Ke", "Jarak (km)"],
)
