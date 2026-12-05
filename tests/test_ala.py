"""Tests for src/ala.py. Standard library only.

    python3 -m unittest discover tests          # offline tests, plus live ALA tests if ALA answers
    ALA_OFFLINE=1 python3 -m unittest discover tests   # offline tests only

Live tests check behaviour, not today's numbers, because ALA's data changes.
"""
import argparse, json, os, sys, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
import ala  # noqa: E402

ala.PROFILE = ala.load_profile(os.path.join(ROOT, "profiles", "qm", "profile.json"))


def ns(**kw):
    base = dict(fq=None, collector=None, author=None, csv=None, show=0, max=500, facet=None, limit=30, all=False, sort="count", place=False)
    base.update(kw)
    return argparse.Namespace(**base)


class Offline(unittest.TestCase):
    def test_regions(self):
        self.assertEqual(ala.region(-28.198, 153.183)["code"], "SEQ")    # Binna Burra (T7107's locality on ALA)
        self.assertEqual(ala.region(-16.81, 145.63)["code"], "FNQ")      # Kuranda
        self.assertIsNone(ala.region(-25.0, 170.0)["code"])              # open sea

    def test_person_filters(self):
        f = ala.person_filters(ns(collector=["Monteith"], author=["Girault"]))
        self.assertEqual(f[0], "text_recordedBy:Monteith")
        self.assertEqual(f[1], "(scientificNameAuthorship:Girault* OR scientificNameAuthorship:\\(Girault*)")
        self.assertIn("name author begins Girault", ala.describe(f))

    def test_row(self):
        r = ala.row({"uuid": "x", "raw_catalogNumber": "T1", "eventDate": 446947200000, "classs": "Amphibia",
                     "raw_scientificName": "A (B) c", "scientificName": "A (D) c", "typeStatus": ["HOLOTYPE"],
                     "sensitive": "generalised", "images": ["i1"], "otherProperties": {"locality": "Here"}})
        self.assertEqual(r["eventDate"], "1984-03-01")
        self.assertEqual(r["class"], "Amphibia")
        self.assertTrue(r["name_differs"])
        self.assertTrue(r["location_generalised"])
        self.assertEqual(r["locality"], "Here")
        self.assertEqual(r["ala_images"], 1)

    def test_urls_only(self):
        ala.URLS_ONLY, ala.CALLED[:], ala._loaded = True, [], None
        try:
            ala.cmd_lookup(ns(number="T3520"))
            self.assertTrue(any("catalogNumber" in u for u in ala.CALLED))
            self.assertTrue(any("lastLoadDate" in u for u in ala.CALLED))
        finally:
            ala.URLS_ONLY = False
            ala._loaded = None

    def test_layers_are_indexed_ones(self):
        self.assertEqual(ala.AREA_LAYERS["ibra"], "cl1048")
        self.assertEqual(ala.AREA_LAYERS["lga"], "cl11170")


def ala_answers():
    if os.environ.get("ALA_OFFLINE"):
        return False
    r = ala.http(ala.SEARCH[0], {"q": ala.base_q(), "pageSize": 0}, timeout=20, tries=1)
    return "totalRecords" in r


@unittest.skipUnless(ala_answers(), "ALA not reachable (or ALA_OFFLINE set)")
class Live(unittest.TestCase):
    def test_lookup_t3520(self):
        d = ala.cmd_lookup(ns(number="T3520"))
        self.assertGreaterEqual(d["records_on_ala"], 1)
        r = d["records"][0]
        self.assertEqual(r["registration_number"], "T3520")
        self.assertIn("name_check", r)
        self.assertTrue(d["shared_number_check"]["checked"])
        self.assertIn("ala_link", d["source"])
        self.assertTrue(d["source"]["ala_last_loaded"]["records_last_loaded"])

    def test_lookup_case(self):
        d = ala.cmd_lookup(ns(number="t3520"))
        self.assertEqual(d["registration_number"], "T3520")

    def test_lookup_missing(self):
        d = ala.cmd_lookup(ns(number="T0000000"))
        self.assertEqual(d["records_on_ala"], 0)
        self.assertTrue(d["notes"])

    def test_count_and_percent(self):
        d = ala.cmd_count(ns(fq=["order:Lepidoptera", "decimalLatitude:*"], of=["order:Lepidoptera"]))
        self.assertLessEqual(d["databased_records"], d["of"]["databased_records"])
        self.assertIn("percent", d)

    def test_facet_sorted_by_count(self):
        d = ala.cmd_facet(ns(field="family", fq=["order:Coleoptera"], limit=5, show=5))
        counts = [v["databased_records"] for v in d["values"]]
        self.assertEqual(counts, sorted(counts, reverse=True))

    def test_split_past_window(self):
        total = ala.search(["family:Tenebrionidae"]).get("totalRecords", 0)
        if total <= ala.WINDOW:
            self.skipTest("Tenebrionidae no longer above the window")
        d = ala.cmd_records(ns(fq=["family:Tenebrionidae"], max=total))
        self.assertEqual(d["records_fetched"], total)

    def test_area(self):
        d = ala.cmd_area(ns(area="Lamington National Park", layer="protected"))
        self.assertEqual(d.get("area_name_used"), "Lamington")
        self.assertGreater(d["databased_records"], 0)

    def test_near(self):
        d = ala.cmd_near(ns(lat=-27.25, lon=152.85, radius=5))
        self.assertGreater(d["databased_records"], 0)


if __name__ == "__main__":
    unittest.main()
