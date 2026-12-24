import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from clothsy_style.catalog import CATALOG
from clothsy_style.clothsy_client import (ClothsyClient, ClothsyNotConfigured,
                                          get_catalog)
from clothsy_style.engine import (color_score, complete_wardrobe, recommend,
                                  score_outfit)
from clothsy_style.web import make_server


class TestCatalog(unittest.TestCase):
    def test_catalog_shape(self):
        self.assertGreaterEqual(len(CATALOG), 24)
        cats = {i.category for i in CATALOG}
        self.assertEqual(cats, {"top", "bottom", "shoes", "outer", "accessory"})
        self.assertEqual(len({i.id for i in CATALOG}), len(CATALOG))  # unique ids
        self.assertTrue(all(i.source == "mock" for i in CATALOG))


class TestColour(unittest.TestCase):
    def test_neutrals_harmonise(self):
        self.assertGreater(color_score("black", "white"), color_score("red", "green"))

    def test_accent_with_neutral_beats_clash(self):
        self.assertGreater(color_score("red", "black"), color_score("red", "green"))


class TestRecommend(unittest.TestCase):
    def test_returns_complete_outfits(self):
        outfits = recommend("work", "spring", "formal", top_n=3)
        self.assertEqual(len(outfits), 3)
        for o in outfits:
            cats = {i.category for i in o.items}
            self.assertTrue({"top", "bottom", "shoes"} <= cats)

    def test_sorted_by_score_and_diversified(self):
        outfits = recommend("daily", "summer", top_n=3)
        scores = [o.score for o in outfits]
        self.assertEqual(scores, sorted(scores, reverse=True))
        cores = {tuple(sorted(i.id for i in o.items if i.category != "accessory"))
                 for o in outfits}
        self.assertEqual(len(cores), len(outfits))

    def test_budget_is_hard_cap(self):
        outfits = recommend("daily", "spring", budget=150, top_n=5)
        self.assertTrue(outfits)
        self.assertTrue(all(o.total_price <= 150 for o in outfits))

    def test_impossible_budget_returns_empty(self):
        self.assertEqual(recommend("daily", "spring", budget=10), [])

    def test_winter_includes_outer_option(self):
        outfits = recommend("daily", "winter", top_n=3)
        self.assertTrue(any(any(i.category == "outer" for i in o.items)
                            for o in outfits))

    def test_deterministic_for_seed(self):
        a = [[i.id for i in o.items] for o in recommend("date", "autumn", seed=3)]
        b = [[i.id for i in o.items] for o in recommend("date", "autumn", seed=3)]
        self.assertEqual(a, b)

    def test_breakdown_and_explanation_present(self):
        o = recommend("work", "spring", "formal", budget=400)[0]
        d = o.to_dict()
        self.assertIn("colour_harmony", d["breakdown"])
        self.assertTrue(d["explanation"])
        json.dumps(d)  # must be JSON-serialisable

    def test_formal_work_beats_street_for_work(self):
        formal = recommend("work", "spring", "formal")[0]
        self.assertTrue(any("formal" in i.styles for i in formal.items))


class TestWardrobe(unittest.TestCase):
    def test_missing_piece_named(self):
        r = complete_wardrobe(["t01", "b01"], "work", "spring")
        self.assertTrue(r["outfits"])
        self.assertEqual(r["missing_piece"]["category"], "shoes")

    def test_unknown_ids_handled(self):
        r = complete_wardrobe(["nope"], "daily", "spring")
        self.assertEqual(r["outfits"], [])
        self.assertIn("note", r)


class TestClothsyAdapter(unittest.TestCase):
    def test_unconfigured_raises_clear_error(self):
        c = ClothsyClient(api_key="", base_url="")
        self.assertFalse(c.configured)
        with self.assertRaises(ClothsyNotConfigured):
            c.search_products("shirt")

    def test_get_catalog_defaults_to_mock(self):
        catalog, mode = get_catalog(ClothsyClient(api_key="", base_url=""))
        self.assertEqual(mode, "mock")
        self.assertEqual(len(catalog), len(CATALOG))


class TestWeb(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = make_server("127.0.0.1", 0)
        cls.port = cls.srv.server_address[1]
        cls.thread = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def _get(self, path):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}") as r:
            return r.status, r.read().decode()

    def test_health_and_page(self):
        status, body = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["mode"], "mock")
        status, body = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("Clothsy Style", body)

    def test_recommend_endpoint(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/recommend",
            data=json.dumps({"occasion": "date", "season": "autumn",
                             "style": "elegant", "budget": 400}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as r:
            d = json.loads(r.read())
        self.assertEqual(d["mode"], "mock")
        self.assertTrue(d["outfits"])
        self.assertTrue(all(o["total_price"] <= 400 for o in d["outfits"]))

    def test_bad_input_400(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/recommend",
            data=json.dumps({"occasion": "moon"}).encode(),
            headers={"Content-Type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
