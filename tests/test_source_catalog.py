import unittest
from rudra_ai.source_catalog import list_sources, get_source, import_readiness, load_catalog, SourceCatalogError

class SourceCatalogTests(unittest.TestCase):
    def test_catalogue_loads_with_unique_ids(self):
        data = load_catalog()
        ids = [item["id"] for item in data["sources"]]
        self.assertGreaterEqual(len(ids), 30)
        self.assertEqual(len(ids), len(set(ids)))

    def test_list_and_filter_sources(self):
        self.assertTrue(any(x["id"] == "wikidata" for x in list_sources()))
        india = list_sources(category="india_government")
        self.assertTrue(india)
        self.assertTrue(all(x["category"] == "india_government" for x in india))
        self.assertTrue(any(x["id"] == "world_bank" for x in list_sources(query="development")))

    def test_get_source(self):
        self.assertEqual(get_source("ncert")["name"], "NCERT")
        self.assertIsNone(get_source("not-a-source"))

    def test_import_requires_approval_and_exact_licence_review(self):
        self.assertFalse(import_readiness("openstax")["ready"])
        pending = import_readiness("openstax", approved=True)
        self.assertIn("licence", pending["reason"])
        reviewed = import_readiness("openstax", approved=True, item_licence_verified=True)
        self.assertFalse(reviewed["ready"])
        self.assertIn("connector", reviewed["reason"])

    def test_metadata_only_never_allows_full_text_import(self):
        result = import_readiness("pubmed", approved=True, item_licence_verified=True)
        self.assertFalse(result["ready"])
        self.assertIn("metadata-only", result["reason"])

if __name__ == "__main__":
    unittest.main()
