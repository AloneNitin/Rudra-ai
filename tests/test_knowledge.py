import tempfile
import unittest
from pathlib import Path
from rudra_ai.knowledge import KnowledgeStore, KnowledgeError

class KnowledgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.store=KnowledgeStore(str(Path(self.tmp.name)/"knowledge.db"))
    def tearDown(self): self.tmp.cleanup()
    def test_requires_approval(self):
        with self.assertRaises(PermissionError): self.store.add_file("notes.txt",b"hello")
    def test_add_and_search(self):
        result=self.store.add_file("science.txt",b"Water is H2O and freezes at zero degrees Celsius.",approved=True)
        self.assertEqual(result["status"],"indexed")
        found=self.store.search("water freezes")
        self.assertTrue(found); self.assertEqual(found[0]["document"],"science.txt")
        self.assertIsNone(found[0]["page"])
    def test_html_extraction_removes_script_and_style_content(self):
        raw=b"<html><head><style>hidden_style_token</style><script>hidden_script_token</script></head><body>Visible Punjab fact &amp; history.</body></html>"
        self.store.add_file("page.html",raw,approved=True)
        found=self.store.search("Punjab")
        self.assertTrue(found)
        self.assertIn("Visible Punjab fact & history",found[0]["content"])
        self.assertNotIn("hidden_script_token",found[0]["content"])
        self.assertNotIn("hidden_style_token",found[0]["content"])

    def test_duplicate_hash(self):
        raw=b"Approved local knowledge."
        self.store.add_file("one.txt",raw,approved=True)
        self.assertEqual(self.store.add_file("renamed.txt",raw,approved=True)["status"],"duplicate")
    def test_unsupported_file(self):
        with self.assertRaises(KnowledgeError): self.store.add_file("bad.exe",b"x",approved=True)
    def test_backup_contains_indexed_documents(self):
        self.store.add_file("backup.txt",b"backup searchable text",approved=True)
        backup_path=str(Path(self.tmp.name)/"backup.db")
        self.store.backup(backup_path)
        copy=KnowledgeStore(backup_path)
        self.assertEqual(copy.list_documents()[0]["name"],"backup.txt")
    def test_external_source_requires_complete_provenance(self):
        with self.assertRaises(KnowledgeError):
            self.store.add_file("source.txt",b"External source text",approved=True,source_id="wikidata")
        with self.assertRaises(KnowledgeError):
            self.store.add_file("source.txt",b"External source text",approved=True,source_id="wikidata",source_url="https://www.wikidata.org/entity/Q1",licence="CC0",attribution="Wikidata",licence_reviewed=False)

    def test_source_provenance_is_searchable_and_exported(self):
        self.store.add_file("wiki.txt",b"Punjab is a region in South Asia.",approved=True,source_id="wikidata",source_title="Punjab item",source_url="https://www.wikidata.org/wiki/Q22424",licence="CC0",attribution="Wikidata contributors",licence_reviewed=True)
        found=self.store.search("Punjab")
        self.assertEqual(found[0]["source_id"],"wikidata")
        self.assertTrue(found[0]["licence_reviewed"])
        self.assertEqual(self.store.list_documents()[0]["licence"],"CC0")
        self.assertEqual(self.store.export()[0]["attribution"],"Wikidata contributors")

    def test_delete_requires_approval(self):
        self.store.add_file("a.md",b"hello",approved=True)
        with self.assertRaises(PermissionError): self.store.delete_document("a.md")
        self.assertTrue(self.store.delete_document("a.md",approved=True))

if __name__=="__main__": unittest.main()
