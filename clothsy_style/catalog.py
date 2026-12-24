"""Built-in mock catalogue. No network, no API key.

When a real Clothsy API key is obtained (manual form, not done here),
replace/augment this catalogue via clothsy_client.ClothsyClient and map
its product fields onto the Item dataclass below.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Item:
    id: str
    name: str
    category: str            # top | bottom | shoes | outer | accessory
    color: str
    styles: tuple = ()       # casual, formal, street, minimal, sporty, elegant
    occasions: tuple = ()    # daily, work, date, party, sport, travel
    seasons: tuple = ()      # spring, summer, autumn, winter
    warmth: int = 1          # 1 (light) .. 5 (heavy)
    price: int = 0           # mock price in USD, for budget filtering only
    source: str = "mock"     # "mock" locally; "clothsy" once the real API is wired


def _i(id, name, cat, color, styles, occ, seasons, warmth, price):
    return Item(id, name, cat, color, tuple(styles), tuple(occ), tuple(seasons), warmth, price)


CATALOG = [
    # tops
    _i("t01", "White Oxford Shirt", "top", "white", ["formal", "minimal"], ["work", "date"], ["spring", "summer", "autumn"], 1, 45),
    _i("t02", "Black Graphic Tee", "top", "black", ["street", "casual"], ["daily", "party"], ["spring", "summer"], 1, 25),
    _i("t03", "Beige Knit Sweater", "top", "beige", ["minimal", "elegant"], ["daily", "date", "work"], ["autumn", "winter"], 3, 60),
    _i("t04", "Blue Denim Shirt", "top", "blue", ["casual"], ["daily", "travel"], ["spring", "autumn"], 2, 40),
    _i("t05", "Red Silk Blouse", "top", "red", ["elegant", "formal"], ["date", "party"], ["spring", "summer", "autumn"], 1, 70),
    _i("t06", "Grey Hoodie", "top", "grey", ["street", "casual", "sporty"], ["daily", "sport", "travel"], ["autumn", "winter"], 3, 35),
    _i("t07", "Green Linen Shirt", "top", "green", ["casual", "minimal"], ["daily", "travel"], ["spring", "summer"], 1, 38),
    _i("t08", "Navy Polo Shirt", "top", "navy", ["casual", "minimal"], ["work", "daily"], ["spring", "summer"], 1, 32),
    # bottoms
    _i("b01", "Black Slim Trousers", "bottom", "black", ["formal", "minimal"], ["work", "date", "party"], ["spring", "summer", "autumn", "winter"], 2, 55),
    _i("b02", "Blue Straight Jeans", "bottom", "blue", ["casual", "street"], ["daily", "travel"], ["spring", "autumn", "winter"], 2, 50),
    _i("b03", "Beige Chinos", "bottom", "beige", ["minimal", "casual"], ["work", "daily"], ["spring", "summer", "autumn"], 1, 42),
    _i("b04", "White Wide-Leg Pants", "bottom", "white", ["elegant", "minimal"], ["date", "party", "work"], ["spring", "summer"], 1, 58),
    _i("b05", "Grey Joggers", "bottom", "grey", ["sporty", "street"], ["sport", "daily", "travel"], ["spring", "autumn", "winter"], 2, 30),
    _i("b06", "Black Pleated Skirt", "bottom", "black", ["elegant", "formal"], ["date", "party", "work"], ["spring", "summer", "autumn"], 1, 48),
    # shoes
    _i("s01", "White Minimal Sneakers", "shoes", "white", ["minimal", "casual", "street"], ["daily", "travel", "work"], ["spring", "summer", "autumn"], 1, 65),
    _i("s02", "Black Leather Loafers", "shoes", "black", ["formal", "elegant"], ["work", "date", "party"], ["spring", "summer", "autumn", "winter"], 2, 85),
    _i("s03", "Brown Suede Boots", "shoes", "brown", ["casual", "elegant"], ["daily", "date"], ["autumn", "winter"], 3, 95),
    _i("s04", "Running Shoes", "shoes", "grey", ["sporty"], ["sport", "daily"], ["spring", "summer", "autumn"], 1, 75),
    _i("s05", "Red High-Top Sneakers", "shoes", "red", ["street"], ["daily", "party"], ["spring", "summer", "autumn"], 1, 70),
    # outer
    _i("o01", "Black Wool Coat", "outer", "black", ["formal", "elegant", "minimal"], ["work", "date", "party"], ["winter", "autumn"], 5, 140),
    _i("o02", "Beige Trench Coat", "outer", "beige", ["elegant", "minimal"], ["work", "date", "travel"], ["spring", "autumn"], 3, 120),
    _i("o03", "Blue Denim Jacket", "outer", "blue", ["casual", "street"], ["daily", "travel"], ["spring", "autumn"], 2, 65),
    _i("o04", "Black Puffer Jacket", "outer", "black", ["sporty", "street", "casual"], ["daily", "sport", "travel"], ["winter"], 5, 90),
    _i("o05", "White Blazer", "outer", "white", ["formal", "elegant"], ["work", "party", "date"], ["spring", "summer"], 1, 95),
    # accessories
    _i("a01", "Brown Leather Belt", "accessory", "brown", ["formal", "casual"], ["work", "daily"], ["spring", "summer", "autumn", "winter"], 1, 28),
    _i("a02", "Black Tote Bag", "accessory", "black", ["minimal", "formal"], ["work", "daily"], ["spring", "summer", "autumn", "winter"], 1, 60),
    _i("a03", "Gold Hoop Earrings", "accessory", "gold", ["elegant"], ["date", "party"], ["spring", "summer", "autumn", "winter"], 1, 22),
    _i("a04", "Grey Wool Scarf", "accessory", "grey", ["minimal", "elegant"], ["daily", "date"], ["winter", "autumn"], 4, 30),
    _i("a05", "Black Baseball Cap", "accessory", "black", ["street", "sporty", "casual"], ["daily", "sport", "travel"], ["spring", "summer"], 1, 18),
]

NEUTRALS = {"black", "white", "grey", "beige", "navy", "brown"}
# Simple complementary / harmonious pairs (undirected).
HARMONY = {
    frozenset(p) for p in [
        ("red", "black"), ("red", "white"), ("red", "beige"),
        ("blue", "white"), ("blue", "beige"), ("blue", "brown"),
        ("green", "beige"), ("green", "brown"), ("green", "white"),
        ("navy", "beige"), ("navy", "white"), ("gold", "black"), ("gold", "red"),
    ]
}

OCCASIONS = ("daily", "work", "date", "party", "sport", "travel")
SEASONS = ("spring", "summer", "autumn", "winter")
STYLES = ("casual", "formal", "street", "minimal", "sporty", "elegant")
