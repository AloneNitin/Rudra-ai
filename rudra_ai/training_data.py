"""Explicit, bounded acquisition of reviewed open training datasets.

Raw training corpora are staged separately from the searchable knowledge library.
No dataset is downloaded or model trained unless the user runs an explicit command.
"""
import json
import os
from pathlib import Path

DATASET_CATALOG_PATH = Path(__file__).with_name("training_datasets.json")

def list_training_datasets():
    """Return reviewed dataset metadata without downloading any content."""
    try:
        data = json.loads(DATASET_CATALOG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise TrainingDataError("Training dataset catalogue is unavailable or invalid") from exc
    if data.get("schema_version") != 1 or not isinstance(data.get("datasets"), list):
        raise TrainingDataError("Unsupported training dataset catalogue schema")
    return [dict(item) for item in data["datasets"]]

DATASET_ID = "ai4bharat/IndicCorpV2"
CONFIGURATION = "indiccorp_v2"
LICENSE = "CC0-1.0"
ALLOWED_SPLITS = {"pa_Guru", "hi_Deva", "en"}
LANGUAGE_NAMES = {"pa_Guru": "Punjabi", "hi_Deva": "Hindi", "en": "English"}

class TrainingDataError(ValueError):
    pass

def download_indiccorp_sample(output_path, language_split="pa_Guru", max_rows=5000,
                              max_bytes=20 * 1024 * 1024, approved=False,
                              dataset_loader=None):
    """Stream a small CC0 IndicCorp subset to local JSONL; never starts training."""
    if not approved:
        raise PermissionError("Dataset download requires explicit user approval")
    if language_split not in ALLOWED_SPLITS:
        raise TrainingDataError("Choose pa_Guru, hi_Deva or en")
    if not isinstance(max_rows, int) or max_rows < 1 or max_rows > 100000:
        raise TrainingDataError("max_rows must be between 1 and 100000")
    if not isinstance(max_bytes, int) or max_bytes < 1024 or max_bytes > 100 * 1024 * 1024:
        raise TrainingDataError("max_bytes must be between 1 KiB and 100 MiB")
    if dataset_loader is None:
        try:
            from datasets import load_dataset
        except ImportError as exc:
            raise TrainingDataError("Install optional dependency: pip install -e '.[training]'") from exc
        dataset_loader = load_dataset

    target = Path(output_path).expanduser()
    if target.suffix.lower() != ".jsonl":
        raise TrainingDataError("Output must use the .jsonl extension")
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_name(target.name + ".partial")
    count = 0
    written = 0
    try:
        stream = dataset_loader(
            DATASET_ID, CONFIGURATION, data_dir=f"data/{language_split}",
            streaming=True
        )
        if hasattr(stream, "keys"):
            available = list(stream.keys())
            if not available:
                raise TrainingDataError("Dataset returned no splits for the selected language")
            chosen = "train" if "train" in available else available[0]
            stream = stream[chosen]
        with temp.open("w", encoding="utf-8", newline="\n") as handle:
            for row in stream:
                value = row.get("text") if isinstance(row, dict) else None
                if not isinstance(value, str) or not value.strip():
                    continue
                record = json.dumps({"text": value.strip(), "language": language_split,
                                     "dataset": DATASET_ID, "license": LICENSE},
                                    ensure_ascii=False) + "\n"
                encoded = record.encode("utf-8")
                if count >= max_rows or written + len(encoded) > max_bytes:
                    break
                handle.write(record)
                written += len(encoded)
                count += 1
        if count == 0:
            raise TrainingDataError("Dataset stream returned no usable text rows; no pack created")
        os.replace(temp, target)
        manifest = {
            "dataset_id": DATASET_ID,
            "configuration": CONFIGURATION,
            "language_split": language_split,
            "language": LANGUAGE_NAMES[language_split],
            "license": LICENSE,
            "source_url": "https://huggingface.co/datasets/ai4bharat/IndicCorpV2",
            "rows": count,
            "bytes": written,
            "format": "jsonl",
            "purpose": "training_data_staging_only",
            "trained": False
        }
        manifest_path = target.with_suffix(".manifest.json")
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                                 encoding="utf-8")
        return {"status": "downloaded", "path": str(target),
                "manifest": str(manifest_path), "rows": count, "bytes": written,
                "trained": False}
    except Exception:
        if temp.exists():
            temp.unlink()
        raise
