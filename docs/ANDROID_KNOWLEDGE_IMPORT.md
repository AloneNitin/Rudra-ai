# Android local knowledge import

The Android app now has a private, bounded text knowledge library. The user
chooses a file through Android's system document picker; the selected bytes are
copied into the app-private `files/knowledge` directory. Rudra does not upload
or share the file.

Supported: TXT, Markdown, CSV, JSON and JSONL/NDJSON. For JSONL, the importer
extracts common text fields such as text, content, sentence, prompt, response,
question and answer. Metadata-only JSON manifests are rejected as having no
readable training examples. Malformed JSONL rows are skipped.

Limits: 20 MiB per selected file, 100 MiB total stored text, and 50 documents.
Files are identified with SHA-256, duplicate imports are rejected, and search
results show the original filename and line number. Imported data is stored
locally and can be searched offline. Search is keyword-based, not semantic.

Selecting a file is the user's explicit approval to copy it into Rudra's
private library. This does not grant the file a redistribution licence and
does not train or fine-tune the model. Training data stays separate from the
factual retrieval library. The chat UI labels retrieved excerpts as excerpts,
not as generated answers.

The local AI model is still not connected to Android chat. Search results are
retrieval only. The Android application still requires a separate model/runtime
integration before it can generate answers from these documents.
