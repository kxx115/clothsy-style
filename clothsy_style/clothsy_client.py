"""Clothsy API adapter — INTERFACE POINT ONLY. No key, no login, no calls.

Status (2026-12-23): the Clothsy API reportedly offers ~100 free calls but
the key is issued via a manual form. Per project rules we did NOT apply for
a key, log in, or submit anything. The whole prototype therefore runs on the
local mock catalogue (catalog.py) and this module only defines where the
real API plugs in once a key exists.

To go live later (manual steps for a human):
  1. Apply for the free key via the official Clothsy form.
  2. Read the official docs and confirm: base URL, auth header name,
     product-search endpoint, recommendation endpoint, rate limits.
     (They are deliberately NOT guessed as facts below — placeholders only.)
  3. export CLOTHSY_API_KEY=...   # never commit it
     export CLOTHSY_BASE_URL=...  # from the official docs
  4. Implement the two TODO methods, mapping response fields onto
     catalog.Item (set source="clothsy"), then pass that catalogue into
     engine.recommend(catalog=...). The scoring/UI layers need no changes.
  5. Budget the ~100 free calls: cache product search results to disk and
     keep mock mode as the default for demos/tests.
"""
from __future__ import annotations

import os


class ClothsyNotConfigured(RuntimeError):
    """Raised when the real API is requested but no key/base URL is set."""


class ClothsyClient:
    def __init__(self, api_key=None, base_url=None):
        self.api_key = api_key or os.environ.get("CLOTHSY_API_KEY")
        self.base_url = base_url or os.environ.get("CLOTHSY_BASE_URL")

    @property
    def configured(self) -> bool:
        return bool(self.api_key and self.base_url)

    def _require(self):
        if not self.configured:
            raise ClothsyNotConfigured(
                "Clothsy API not configured: set CLOTHSY_API_KEY and "
                "CLOTHSY_BASE_URL (key comes from the official manual form). "
                "Until then the app runs in mock mode — this is expected.")

    def search_products(self, query, category=None, limit=20):
        """TODO(live): GET {base_url}/<search-endpoint-from-docs> with the
        documented auth header; map results to catalog.Item(source='clothsy').
        Cache responses locally to conserve the free-call quota."""
        self._require()
        raise NotImplementedError("Wire this to the official Clothsy docs once a key exists.")

    def get_recommendations(self, occasion=None, season=None, style=None):
        """TODO(live): call the documented recommendation endpoint if one
        exists; otherwise feed search_products() output into
        engine.recommend(catalog=...) and keep our transparent scoring."""
        self._require()
        raise NotImplementedError("Wire this to the official Clothsy docs once a key exists.")


def get_catalog(client=None):
    """Return (catalog, mode). Mock unless a configured client is supplied
    AND its live methods have been implemented."""
    client = client or ClothsyClient()
    if client.configured:
        try:
            return client.search_products(""), "clothsy"
        except (ClothsyNotConfigured, NotImplementedError):
            pass
    from .catalog import CATALOG
    return CATALOG, "mock"
