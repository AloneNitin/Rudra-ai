# Rudra AI

Punjabi-first local AI assistant with a user-approved knowledge library.

See RULES.md for the approved operating specification.

## Quick start

Requires Python 3.10+ and local Ollama.

1. Install Ollama and download a model: ollama pull llama3.2:3b
2. Create a virtual environment.
3. Install the project: pip install -e ".[test]"
4. Start Rudra: python -m rudra_ai.cli

Rudra uses local Ollama by default. OpenAI, Gemini and Anthropic cloud-provider use is disabled to comply with the individually approved no-paid-API rule. No cloud model is used as a fallback.

## Open training datasets

Rudra now includes a reviewed training-data catalogue and a bounded, opt-in AI4Bharat IndicCorp v2 downloader for small Punjabi, Hindi and English samples. It stages raw text locally as JSONL; it does not train the model or mix raw pretraining data into the factual knowledge library. See [docs/TRAINING_DATA.md](docs/TRAINING_DATA.md). Install the optional dependency with `pip install -e ".[training]"`, list sources with `python -m rudra_ai.cli --list-training-datasets`, and use `--download-indiccorp` only after reviewing the size and terms. Downloads require typing `DOWNLOAD` and stay out of Git.

## Knowledge sources

The curated source catalogue is at [knowledge_sources/catalog.json](knowledge_sources/catalog.json). The application also bundles this catalogue as package data in `rudra_ai/knowledge_sources.json` and exposes read-only source browsing endpoints. Indexed documents now preserve optional source ID, item title, item URL, exact licence, attribution and a user-confirmed licence-review flag; these fields are returned with search hits and exports. External-source uploads require the catalogue source ID, item URL, licence, attribution and explicit licence-review confirmation in addition to upload approval. This records provenance; it does not independently certify that a licence statement is true or grant reuse rights. It currently covers general reference, education, books, research metadata, health research, Indian government/statistical/education sources, global datasets, agriculture, geography, biodiversity, science, food and user-approved files.

**Important:** this is a discovery catalogue, not a downloader or a claim that every listed item is freely reusable. Each source is marked as catalogue-only, metadata-only or requiring item-level licence review. Rudra must show the exact source, licence, attribution and size and obtain user approval before downloading or indexing content. Do not scrape entire sites or redistribute copyrighted content. The catalogue is designed to be extended with reviewed source manifests and small, resumable knowledge packs.


## GitHub open-data discovery

Rudra can search public GitHub dataset repositories without cloning or downloading their contents:

```sh
python -m rudra_ai.cli --discover-github-data "Punjabi dataset"
python -m rudra_ai.cli --discover-github-data "Hindi speech corpus" --github-results 10
```

The optional localhost API also exposes `GET /knowledge/github/discover?q=Punjabi%20dataset&limit=10`. Every result is marked for exact dataset-level licence review. Repository-level licence metadata is not proof that its data files or upstream components are reusable. Discovery does not download, index or train. See [docs/GITHUB_OPEN_DATA_DISCOVERY.md](docs/GITHUB_OPEN_DATA_DISCOVERY.md).


The local SQLite knowledge library supports TXT, Markdown, CSV, JSON and HTML directly. PDF support requires pypdf; DOCX support requires python-docx. Install optional parsers with pip install -e ".[documents]".

Add a file with interactive approval:
python -m rudra_ai.cli --add-file ./my-notes.pdf

Browse the curated source catalogue (metadata only; no downloads):
python -m rudra_ai.cli --list-sources

Search the source catalogue:
python -m rudra_ai.cli --search-sources "India"

List indexed files:
python -m rudra_ai.cli --list-knowledge

Search indexed files:
python -m rudra_ai.cli --search-knowledge "your search terms"

Back up the knowledge database:
python -m rudra_ai.cli --backup-knowledge ./rudra-knowledge-backup.sqlite3

Back up personal memory:
python -m rudra_ai.cli --backup-memory ./rudra-memory-backup.sqlite3

The Python API also provides KnowledgeStore.add_file(name, bytes, approved=True), search(), list_documents() and delete_document(name, approved=True). Files are processed locally, limited to 25 MiB, deduplicated by SHA-256 and indexed in SQLite FTS5. PDF citations include page numbers. Other supported formats cite the filename. Scanned PDFs require OCR, which is not included yet.

## Local HTTP API

Install optional API dependencies with pip install -e ".[api,documents]" and run:
uvicorn rudra_ai.api:app --host 127.0.0.1 --port 8000

Endpoints: GET /health, POST /chat, GET /knowledge, GET /knowledge/sources, GET /knowledge/sources/{source_id}, GET /knowledge/github/discover, POST /knowledge/upload, POST /knowledge/search and DELETE /knowledge/{name}. Source and GitHub discovery endpoints expose metadata only; they do not download or index external content. File upload and deletion require explicit approval flags. Chat history is not saved unless remember=true is explicitly supplied.

The API has no authentication. Keep it bound to localhost; do not expose it to a network or other users.

## Memory and privacy

Personal facts require remember(fact, approved=True). Chat history is not stored by default. Optional Fernet encryption is available with the security extra and RUDRA_MEMORY_KEY. Keep encryption keys separately; losing a key makes encrypted data unrecoverable.

## Tests

Run python -m unittest discover -s tests -v

## Current limitations

This is not literally all world knowledge. Coverage grows from your approved files and approved open sources. Search uses SQLite full-text search, not semantic/vector RAG. Live web research, OCR for scanned PDFs, voice, camera, video analysis, native apps, multi-agent tools and external integrations are not implemented. Local model downloads require internet bandwidth and disk space. The API is a localhost development service, not a production multi-user server.

## Android application

The Android Compose project is under `app/`. See [docs/ANDROID_APK_BUILD.md](docs/ANDROID_APK_BUILD.md) for building a debug APK and the single-APK offline-model packaging target. The current Android app is a UI shell; local inference and the bundled model are not integrated yet.

## Android voice support

The Android app uses the device's speech recognition and text-to-speech services for microphone input and spoken replies, with Punjabi, Hindi and English selection. See [docs/ANDROID_APK_BUILD.md](docs/ANDROID_APK_BUILD.md). Offline recognition and voice availability depend on the installed Android speech service and downloaded language packs; this is not yet a bundled standalone speech model.
