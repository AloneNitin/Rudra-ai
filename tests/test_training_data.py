import json
import tempfile
import unittest
from pathlib import Path
from rudra_ai.training_data import download_indiccorp_sample, TrainingDataError, list_training_datasets

class TrainingDataTests(unittest.TestCase):
    def fake_loader(self, *args, **kwargs):
        self.loader_args = (args, kwargs)
        return iter([{"text": "ਪੰਜਾਬੀ ਭਾਸ਼ਾ"}, {"text": "हिन्दी भाषा"},
                     {"text": "English language"}, {"text": ""}])

    def test_training_catalogue_has_unique_ids_and_indic_sources(self):
        entries = list_training_datasets()
        ids = [entry["id"] for entry in entries]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertIn("indiccorp_v2", ids)
        self.assertIn("common_voice_27_pa_in", ids)

    def test_requires_explicit_approval(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(PermissionError):
                download_indiccorp_sample(Path(folder) / "sample.jsonl")

    def test_downloads_bounded_local_sample_and_manifest(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "sample.jsonl"
            result = download_indiccorp_sample(target, "pa_Guru", max_rows=2,
                max_bytes=10000, approved=True, dataset_loader=self.fake_loader)
            self.assertEqual(result["rows"], 2)
            self.assertFalse(result["trained"])
            rows = [json.loads(line) for line in target.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["license"], "CC0-1.0")
            manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
            self.assertEqual(manifest["purpose"], "training_data_staging_only")
            self.assertFalse(manifest["trained"])

    def test_rejects_unknown_language_and_oversize_budget(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(TrainingDataError):
                download_indiccorp_sample(Path(folder) / "x.jsonl", "xx", approved=True,
                    dataset_loader=self.fake_loader)
            with self.assertRaises(TrainingDataError):
                download_indiccorp_sample(Path(folder) / "x.jsonl", max_bytes=200*1024*1024,
                    approved=True, dataset_loader=self.fake_loader)

    def test_rejects_non_jsonl_output(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(TrainingDataError):
                download_indiccorp_sample(Path(folder) / "x.txt", approved=True,
                    dataset_loader=self.fake_loader)

if __name__ == "__main__":
    unittest.main()
