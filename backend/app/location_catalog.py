"""India state/UT and city catalog loaded from the imported city dataset."""

import json
from pathlib import Path


STATE_CENTERS: dict[str, tuple[float, float]] = {
    "Andaman and Nicobar Islands": (11.6234, 92.7265), "Andhra Pradesh": (16.5062, 80.6480), "Arunachal Pradesh": (27.0844, 93.6053),
    "Assam": (26.1445, 91.7362), "Bihar": (25.5941, 85.1376), "Chandigarh": (30.7333, 76.7794), "Chhattisgarh": (21.2514, 81.6296),
    "Dadra and Nagar Haveli and Daman and Diu": (20.3974, 72.8328), "Delhi": (28.6139, 77.2090), "Goa": (15.4909, 73.8278),
    "Gujarat": (23.0225, 72.5714), "Haryana": (29.0588, 76.0856), "Himachal Pradesh": (31.1048, 77.1734), "Jammu and Kashmir": (34.0837, 74.7973),
    "Jharkhand": (23.3441, 85.3096), "Karnataka": (12.9716, 77.5946), "Kerala": (9.9312, 76.2673), "Ladakh": (34.1526, 77.5771),
    "Lakshadweep": (10.5667, 72.6417), "Madhya Pradesh": (23.2599, 77.4126), "Maharashtra": (19.0760, 72.8777), "Manipur": (24.8170, 93.9368),
    "Meghalaya": (25.5788, 91.8933), "Mizoram": (23.7271, 92.7176), "Nagaland": (25.6751, 94.1086), "Odisha": (20.2961, 85.8245),
    "Puducherry": (11.9416, 79.8083), "Punjab": (30.9010, 75.8573), "Rajasthan": (26.9124, 75.7873), "Sikkim": (27.3389, 88.6065),
    "Tamil Nadu": (13.0827, 80.2707), "Telangana": (17.3850, 78.4867), "Tripura": (23.8315, 91.2868), "Uttar Pradesh": (26.8467, 80.9462),
    "Uttarakhand": (30.3165, 78.0322), "West Bengal": (22.5726, 88.3639),
}

_FALLBACK_CITIES: dict[str, list[str]] = {
    "Dadra and Nagar Haveli and Daman and Diu": ["Daman", "Diu", "Silvassa"],
    "Ladakh": ["Kargil", "Leh"],
    "Lakshadweep": ["Agatti", "Andrott", "Kavaratti"],
    "Sikkim": ["Gangtok", "Gyalshing", "Mangan", "Namchi"],
}


def _load_location_catalog() -> dict[str, list[str]]:
    source_path = Path(__file__).with_name("data") / "india-cities-source.json"
    raw = json.loads(source_path.read_text(encoding="utf-8"))
    catalog = {state: [] for state in STATE_CENTERS}
    aliases = {
        "Karnatka": "Karnataka",
        "Himachal Praddesh": "Himachal Pradesh",
        "Dadra and Nagar Haveli": "Dadra and Nagar Haveli and Daman and Diu",
    }
    for source_state, cities in raw.items():
        state = aliases.get(source_state, source_state)
        if state in catalog:
            catalog[state].extend(str(city).replace("*", "").strip() for city in cities)
    for state, cities in _FALLBACK_CITIES.items():
        catalog[state].extend(cities)
    return {state: sorted(set(cities), key=str.casefold) for state, cities in catalog.items()}


LOCATION_CATALOG = _load_location_catalog()


def build_city_catalog() -> list[tuple[str, str, str, float, float, str]]:
    catalog = []
    for state, cities in LOCATION_CATALOG.items():
        latitude, longitude = STATE_CENTERS[state]
        for index, city in enumerate(cities):
            # Synthetic coordinates keep demo markers distributed without claiming live city data.
            offset = (index - (len(cities) - 1) / 2) * 0.012
            pincode = str(100000 + len(catalog)).zfill(6)
            catalog.append((state, city, city, round(latitude + offset, 4), round(longitude + offset, 4), pincode))
    return catalog
