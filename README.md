# Rudra AI

**Punjabi-first AI assistant foundation — Amritsar to the world.**

This repository is evolving from standalone demonstrations into a modular assistant. The current working foundation provides provider-backed chat, basic language-script detection, local SQLite conversation memory, explicitly approved saved facts, a CLI, an optional HTTP API and automated unit tests.

## Quick start

Python 3.10+ is required.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -e ".[test]"
```

### Local model (default)

Install [Ollama](https://ollama.com/) separately and download a model:

```bash
ollama pull llama3.2:3b
python -m rudra_ai.cli
```

Rudra connects to local Ollama at `http://localhost:11434` by default. The model itself is not bundled with this repository.

### Cloud model providers

Set environment variables; never hardcode keys:

- OpenAI: `RUDRA_PROVIDER=openai`, `RUDRA_MODEL=gpt-4o-mini`, `OPENAI_API_KEY=...`
- Gemini: `RUDRA_PROVIDER=gemini`, `GEMINI_API_KEY=...`
- Anthropic: `RUDRA_PROVIDER=anthropic`, `ANTHROPIC_API_KEY=...`

Optional `RUDRA_BASE_URL` overrides the OpenAI-compatible endpoint. Use OS environment settings or a secrets manager. Never commit secrets.

### Memory and privacy

Conversation history is stored locally in `rudra_memory.sqlite3`. Memory facts require explicit approval via `remember(fact, approved=True)`. The CLI's `/forget` command asks for confirmation before deleting history.

To encrypt memory at rest, install `pip install '.[security]'`, generate a Fernet key using Python's `cryptography` package, and set `RUDRA_MEMORY_KEY`. Store the key separately; losing it makes encrypted memory unrecoverable. Existing unencrypted database rows are not automatically migrated when encryption is enabled.

### CLI and API

```bash
python -m rudra_ai.cli --once "ਸਤ ਸ੍ਰੀ ਅਕਾਲ"
pip install -e ".[api]"
uvicorn rudra_ai.api:app --host 127.0.0.1 --port 8000
```

API endpoints: `GET /health` and `POST /chat` with `{"message":"ਸਤ ਸ੍ਰੀ ਅਕਾਲ"}`. The starter API has no authentication; keep it on localhost and do not expose it publicly.

### Tests

```bash
python -m unittest discover -s tests -v
```

## Implemented in this foundation

- Provider adapters for local Ollama, OpenAI, Gemini and Anthropic.
- Punjabi-first system instructions and basic script detection for Punjabi, Hindi, Bengali, Gujarati, Tamil, Telugu, Kannada, Malayalam, Arabic, Russian, Chinese, Japanese and Korean, plus heuristic Roman Punjabi detection.
- SQLite chat history, keyword-based memory retrieval, opt-in facts and delete-all memory.
- Optional Fernet encryption for memory at rest.
- Command-line chat and optional FastAPI chat/health endpoints.
- Automated unit tests and GitHub Actions test workflow.

## Not yet implemented

The following selected features still require substantial work, separate integrations, credentials, hardware or native application projects. They are not complete just because they appear in the original vision:

- High-quality 100+ language translation and reliable language identification.
- Live streaming voice conversations, Punjabi TTS voices, voice selection and STT.
- Camera/live object recognition, image understanding, OCR, PDF/document parsing, chart understanding and video analysis.
- Internet search, latest news, source citations, scientific research retrieval and fact-checking.
- Image/video generation, slide/document/PDF generation, website/app generation, voiceovers and subtitles.
- Reminders, scheduled tasks, calendar, email, weather and travel integrations.
- Working Telegram, GitHub, YouTube, Google Drive and cloud-storage connectors; automated encrypted backups and restore.
- Embeddings/vector RAG, curated knowledge ingestion, fine-tuning, multi-agent workflows, permissioned computer-use automation, plugin marketplace and public API authentication.
- Android, web, Windows, iPhone and Mac user applications; production-grade chat and voice UI, themes and accessibility.
- Full security review, per-user authorization, key rotation, retention controls, monitoring and deployment.

## Security limitations

- Ollama is the default local provider. Cloud providers receive prompts when explicitly configured.
- SQLite memory is unencrypted unless a Fernet key is configured and the optional dependency is installed.
- The API has no authentication or rate limiting.
- Memory retrieval is keyword-based, not semantic RAG.
- Provider credentials, model availability and API terms are controlled by their respective vendors.
