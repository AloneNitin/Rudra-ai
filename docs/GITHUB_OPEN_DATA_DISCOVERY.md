# Rudra GitHub open-data discovery

Rudra can search public GitHub repository metadata for dataset projects. The
feature is deliberately metadata-only: it does not clone repositories, execute
code, download model weights, or import dataset rows.

## Run from an Android phone using GitHub Actions

1. Open the [Rudra GitHub discovery workflow](https://github.com/AloneNitin/Rudra-ai/actions/workflows/rudra-github-discovery.yml).
2. Tap **Run workflow**.
3. Enter a search such as `Punjabi dataset`, `Hindi speech corpus`,
   `Indic language instruction dataset`, or `open source science dataset`.
4. Choose 5, 10, or 20 results and start the workflow.
5. Open the completed run and download the `rudra-github-discovery-report` artifact.

The report contains repository metadata and review warnings, not the dataset
contents. This workflow is manual-only and does not change Rudra's code or
automatically import anything.

## Use from the command line

```sh
python -m rudra_ai.cli --discover-github-data "Punjabi dataset"
python -m rudra_ai.cli --discover-github-data "Hindi speech corpus" --github-results 10
python -m rudra_ai.cli --discover-github-data "Indic language instruction dataset"
```

The command uses the public GitHub Search API. Unauthenticated search is
rate-limited, so retry later if GitHub reports a rate limit. Search results
are saved nowhere automatically.

## Optional localhost API

With the `api` extra installed, use:

```
GET /knowledge/github/discover?q=Punjabi%20dataset&limit=10
```

Keep the API bound to localhost. It has no authentication.

## Review before importing

Every result is marked `needs_item_level_review`, even when GitHub reports a
repository-level licence such as CC0 or MIT. A repository's licence file does
not necessarily cover dataset files, model weights, third-party material,
personal data, or upstream sources. Before any import, review:

1. The exact dataset card and the specific files to be used.
2. Dataset-level and upstream component licences and attribution.
3. Personal, sensitive, confidential, or unsafe content.
4. Dataset size, language, quality, provenance, and intended purpose.
5. A small bounded download budget and explicit user approval.

Discovery does not download, index, train, or modify the knowledge library.
Training remains a separate action requiring separate approval. Never put raw
corpora or model weights in Git or the APK.
