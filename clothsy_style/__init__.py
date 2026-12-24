"""Clothsy Style — outfit recommendation prototype (mock mode, offline)."""
from .catalog import CATALOG, Item
from .engine import Outfit, complete_wardrobe, explain, recommend, score_outfit

__version__ = "0.1.0"
__all__ = ["CATALOG", "Item", "Outfit", "complete_wardrobe", "explain",
           "recommend", "score_outfit", "__version__"]
