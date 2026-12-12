"""Read-only catalogue for curated knowledge sources; never downloads content."""
import json
from pathlib import Path

_CATALOG_PATH = Path(__file__).with_name("knowledge_sources.json")
_ALLOWED_STATUSES = {"catalogue_only", "item_level_review", "metadata_only"}

class SourceCatalogError(ValueError):
    pass

def load_catalog():
    """Load and validate the bundled source catalogue."""
    try:
        data = json.loads(_CATALOG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SourceCatalogError("Knowledge source catalogue is unavailable or invalid") from exc
    if data.get("schema_version") != 1 or not isinstance(data.get("sources"), list):
        raise SourceCatalogError("Unsupported knowledge source catalogue schema")
    seen = set()
    for source in data["sources"]:
        required = ("id", "name", "category", "licence", "status", "notes")
        if any(not isinstance(source.get(key), str) or not source[key].strip() for key in required):
            raise SourceCatalogError("A source entry is missing required metadata")
        if source["id"] in seen:
            raise SourceCatalogError("Duplicate source id: " + source["id"])
        if source["status"] not in _ALLOWED_STATUSES:
            raise SourceCatalogError("Invalid source status: " + source["status"])
        seen.add(source["id"])
    return data

def list_sources(category=None, query=None):
    """Return source metadata only; does not fetch, download, or index source content."""
    sources = load_catalog()["sources"]
    needle = (query or "").casefold().strip()
    return [dict(item) for item in sources
            if (not category or item["category"] == category)
            and (not needle or needle in " ".join(str(v) for v in item.values()).casefold())]

def get_source(source_id):
    for source in load_catalog()["sources"]:
        if source["id"] == source_id:
            return dict(source)
    return None

def import_readiness(source_id, item_licence_verified=False, approved=False):
    """Explain whether a specific item may proceed to a separate, explicit import flow."""
    source = get_source(source_id)
    if source is None:
        raise SourceCatalogError("Unknown source id")
    if not approved:
        return {"ready": False, "reason": "User approval is required before download or indexing."}
    if source["status"] == "metadata_only":
        return {"ready": False, "reason": "This source is metadata-only; full-text import needs separate rights review."}
    if source["status"] == "catalogue_only":
        return {"ready": False, "reason": "This source is catalogue-only; no import connector is configured."}
    if not item_licence_verified:
        return {"ready": False, "reason": "Verify the exact item's licence and attribution terms before import."}
    return {"ready": False, "reason": "Catalogue approval is not a downloader. A reviewed connector and item manifest are still required."}
