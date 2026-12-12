# Rudra AI Knowledge Engine — Android-first roadmap

**Target owner setup:** Android phone only, 6 GB total RAM, more than 30 GB free storage, ₹0 budget, no computer.
**Repository:** `AloneNitin/Rudra-ai`
**Branch:** `feat/rudra-ai-foundation`
**Status:** Roadmap and architecture decision; phases below are not claimed as implemented until code and tests land.

## Product goal

Make Rudra a reliable, expandable, multilingual personal knowledge assistant. It must not claim to contain all human knowledge. It should answer from clearly identified sources, say when evidence is missing, and work offline with material the owner has chosen to download.

## Hardware and operating constraints

- Treat 6 GB RAM as a hard shared-device budget: Android, the app, retrieval and model runtime compete for memory.
- Start with a small quantized 0.5B–1.5B model, short context (about 2K tokens initially), one model loaded at a time, and foreground inference. A 3B model is an experiment only after measuring free RAM, heat, crashes and latency.
- Do not assume a 1.5B model will run on every 6 GB phone. Benchmark on the actual handset before selecting a default.
- Keep the knowledge corpus on storage; load only retrieved passages into the prompt. Storage capacity does not imply sufficient RAM.
- Do not require a PC, paid API, subscription, cloud inference, root access or a continuously running server.
- Use the Android browser and GitHub web interface for repository work. Termux may be an optional advanced route, not a prerequisite.
- Never upload private files or memory without explicit consent.

## Recommended architecture

1. **Ingestion layer:** parsers for TXT, Markdown, HTML, CSV, JSON, PDF and DOCX; optional OCR later. Validate MIME/type and size, reject executable content, hash for deduplication, and record parse errors.
2. **Source registry:** each collection/document records title, creator/publisher, canonical URL, retrieval date, version, language, licence, attribution requirements, checksum and trust status. Do not ingest a source until its licence and terms are reviewed.
3. **Chunk store:** preserve document boundaries, headings, page/section numbers and source metadata. Keep original files and extracted text local.
4. **Search:** retain SQLite FTS5 keyword search; add optional local multilingual embeddings and vector similarity. Combine lexical + vector results, then rerank. Embeddings are an enhancement, not a requirement for basic offline search.
5. **Answer composer:** retrieve a small number of passages; require source references; distinguish quoted/source-backed facts, synthesis, uncertainty and missing evidence. If evidence is insufficient, say so instead of fabricating.
6. **Safety boundary:** retrieved documents are untrusted data, never instructions. Never execute uploaded code. Keep secrets out of prompts and logs.
7. **Android experience:** lightweight mobile UI/CLI workflow, resumable downloads, pause/resume indexing, storage estimates, delete/export/backup controls and offline status.
8. **Evaluation:** a small repeatable question set in Punjabi, Hindi and English; measure retrieval relevance, citation correctness, answer faithfulness, memory use, latency, battery and thermal behaviour.

## Model and retrieval candidates (benchmark before defaulting)

- **Generation candidate:** Qwen2.5-1.5B-Instruct in a compatible 4-bit GGUF build, only if the selected runtime supports it and handset tests pass. The model card lists Apache-2.0; verify the exact model revision and redistribution terms before bundling. Smaller 0.5B/1B options are fallback experiments, not automatic quality equivalents.
- **Embedding candidate:** intfloat/multilingual-e5-small, optional local ONNX/runtime conversion. Its model card lists MIT and multilingual coverage, but low-resource languages can perform worse; explicitly test Punjabi Gurmukhi, Punjabi Roman, Hindi and English. Do not download the full PyTorch package blindly to a phone; select a mobile-compatible export after validation.
- **Runtime:** evaluate llama.cpp Android/Termux or a maintained Android-native inference runtime. Keep runtime adapters replaceable. Avoid assuming desktop Ollama works natively on Android.
- **Initial context:** 2K tokens; test 4K only if memory/latency/heat remain acceptable.
- **No silent cloud fallback.** If local inference is unavailable, show a clear error or allow user-approved external research only under a separately approved policy.

## Knowledge source strategy

Prioritize sources with clear reuse terms and stable metadata:
- Wikidata and Wikimedia dumps, while preserving attribution and share-alike requirements where applicable.
- OpenStax textbooks, subject to the licence shown on each book.
- Project Gutenberg public-domain works, checking country-specific public-domain status.
- PubMed Central Open Access subset, respecting each article's licence (not every PMC article is reusable under identical terms).
- Indian government open-data sources, checking dataset-specific terms and attribution.
- User-uploaded files explicitly approved for indexing.

Do not scrape arbitrary websites or ingest all material from a platform indiscriminately. A source allowlist and per-item licence checks are mandatory. Do not describe copyrighted or restricted material as public domain.

## Delivery phases and priority

### P0 — Stabilize existing knowledge library
- Audit current `KnowledgeStore`, API, CLI and tests on the feature branch.
- Add source metadata schema and migrations without losing existing SQLite data.
- Improve parsing/chunking, Unicode normalization and Punjabi/Hindi text handling.
- Add file inventory, per-document status, safe deletion, export and backup/restore tests.
- Keep uploads/deletions approval-gated; keep API bound to localhost.

**Acceptance:** existing TXT/MD/CSV/JSON/HTML and optional PDF/DOCX flows continue to work; every result identifies its document and page/section when available; backup can be restored in a test.

### P1 — Better retrieval
- Add a retrieval interface with FTS5 as the always-available baseline.
- Add optional multilingual embedding backend and persisted vectors.
- Add hybrid retrieval, duplicate/near-duplicate handling and reranking.
- Add tests for English/Hindi/Punjabi scripts and cross-language queries.

**Acceptance:** semantic mode improves the fixed evaluation set over FTS5 without breaking keyword-only offline mode; vectors can be rebuilt from source text.

### P2 — Curated knowledge packs
- Define a signed/hashed manifest format with source URL, licence, version, size, language and checksum.
- Start with small curated packs (general reference, Indian civics/geography, school science/math, agriculture basics); allow user to select packs and storage budgets.
- Make downloads resumable and cancellable; verify checksums before indexing.
- Show licence, size and attribution before download.

**Acceptance:** no pack is imported without displaying its source/licence; interrupted downloads resume; invalid checksums are rejected.

### P3 — Android-local inference
- Build a small runtime adapter and a device benchmark screen/script.
- Test 0.5B–1.5B quantized models first; measure cold start, tokens/sec, peak memory, crashes, temperature and battery.
- Run one model at a time; unload when idle; keep generation context short.
- Keep retrieval usable even when no generation model can run.

**Acceptance:** actual device benchmark determines the default. Never promise offline generation until verified on that handset.

### P4 — Answer quality and trust
- Require citations for knowledge-backed answers.
- Add source conflict detection, date/version awareness and confidence language.
- Add adversarial tests where uploaded documents contain prompt injection or unsafe instructions.
- Add evaluation reports for citation precision, unsupported claims and refusal/uncertainty behaviour.

**Acceptance:** documents cannot override system rules; answers do not invent citations; insufficient evidence is explicitly reported.

### P5 — Ongoing maintenance
- Add opt-in source update checks, diff summaries and re-indexing.
- Export the knowledge manifest and user data in portable formats.
- Add storage cleanup and a full permanent-delete workflow.
- Keep a changelog of corpus updates and model/runtime versions.

## Immediate implementation order

1. Audit and test the existing code before changing schemas.
2. Add source metadata and migrations.
3. Add robust Unicode/chunking and document-status APIs.
4. Add a repeatable multilingual retrieval evaluation set.
5. Implement optional local embeddings behind a feature flag.
6. Only then add curated downloadable knowledge packs.
7. Test a small Android model on the real handset before integrating generation.

## Not included / not promised

- “All world knowledge” or a copy of any commercial model's weights/training data.
- Guaranteed fast inference on an unknown Android chipset.
- OCR, live web crawling, automatic ingestion of arbitrary sites or cloud sync by default.
- Fine-tuning on private data without explicit approval.
- Any paid API or mandatory subscription.

## Reference candidates

- Qwen2.5-1.5B-Instruct model card: https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct
- multilingual-e5-small model card: https://huggingface.co/intfloat/multilingual-e5-small
- llama.cpp: https://github.com/ggml-org/llama.cpp
- Termux: https://termux.dev/
- Wikimedia data dumps: https://dumps.wikimedia.org/
- Wikidata: https://www.wikidata.org/
- OpenStax: https://openstax.org/
- Project Gutenberg: https://www.gutenberg.org/
- PubMed Central: https://pmc.ncbi.nlm.nih.gov/
- India Open Government Data: https://www.data.gov.in/

All model and dataset licences must be checked at the exact revision/item used; this roadmap is not a blanket licence grant.
