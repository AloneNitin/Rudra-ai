# Open training data for Rudra AI

## What is included now

The dataset catalogue is in `training_datasets/catalog.json` and is bundled with the Python package. It distinguishes language pretraining, instruction fine-tuning, speech-recognition data, safety evaluation and structured knowledge. A public download page does not imply that every component has identical reuse rights.

The first bounded downloader supports **AI4Bharat IndicCorp v2**. Its dataset card states CC0-1.0 for the released dataset. It contains raw text, including Punjabi, Hindi and English. This is a language pretraining corpus, not a curated factual knowledge base. The downloader streams only a user-selected language subset into a local JSONL staging file, with a hard row and byte limit and a provenance manifest. It does not train a model or put raw corpus data into Git or the APK.

## One-tap GitHub Actions workflow from an Android phone

A manual GitHub Actions workflow is provided at `.github/workflows/rudra-training-data.yml`. Open the repository on your phone, choose **Actions → Build small Rudra open training-data pack → Run workflow**, keep the default Punjabi / 1,000-row / 5 MiB sample or choose Hindi/English, then download the resulting artifact ZIP from that run. The workflow is manual-only; it does not fetch datasets on every commit. The artifact includes JSONL plus its licence/provenance manifest and expires after 14 days. After downloading, extract the pack into Rudra's private training-data storage. This staging pack is not yet wired into Android model fine-tuning.

## Android / Termux workflow

1. Install Python in Termux and obtain the Rudra source checkout on the phone.
2. Install Rudra and its optional dataset dependency:
   `pip install -e ".[training,test]"`
3. Browse the registry:
   `python -m rudra_ai.cli --list-training-datasets`
4. Download a small Punjabi sample (the command asks you to type DOWNLOAD):
   `python -m rudra_ai.cli --download-indiccorp ./rudra_training/indiccorp-punjabi.jsonl --language-split pa_Guru --max-rows 5000 --max-mb 20`
5. Hindi:
   `python -m rudra_ai.cli --download-indiccorp ./rudra_training/indiccorp-hindi.jsonl --language-split hi_Deva --max-rows 5000 --max-mb 20`
6. English:
   `python -m rudra_ai.cli --download-indiccorp ./rudra_training/indiccorp-english.jsonl --language-split en --max-rows 5000 --max-mb 20`

The JSONL file and adjacent manifest stay on the phone. The full Hugging Face dataset listing reports roughly 481 million rows and about 275 GB total, so do not attempt to download the full corpus to this phone. The default limits are intentionally small. Increase only after checking storage, data quality and dataset terms. The optional `datasets` package can be large; this is not part of the Android APK.

## Other useful open resources

- **Mozilla Common Voice Punjabi (India):** speech-recognition audio/transcripts; the current dataset listing identifies locale `pa-IN`, CC0-1.0 and an approximately 104.81 MB release. This is for speech model training/evaluation, not chatbot knowledge. Verify current release before download.
- **AI4Bharat Sangraha:** very large multilingual pretraining resource covering Punjabi and Hindi. It contains material from different upstream sources; review component-level rights before using it.
- **AI4Bharat IndicAlign-Instruct:** instruction fine-tuning resource; inspect the licence and provenance of each component before training.
- **AI4Bharat IndicAlign-Toxic:** safety evaluation/alignment material; review carefully and do not treat toxic prompts as ordinary knowledge.
- **Wikidata structured data:** CC0; use targeted extracts rather than the enormous full dump.

## Important limits

- Downloading data is not the same as training the model. Fine-tuning requires a separate training pipeline and hardware. This phone-oriented setup stages a small dataset sample only.
- The IndicCorp importer is intentionally separate from Rudra's searchable SQLite knowledge store. Raw pretraining text is noisy and should not be presented as verified factual knowledge.
- Common Voice audio has not been downloaded or integrated into Rudra's Android speech engine.
- Sangraha and IndicAlign have not been downloaded; their exact component licences need review.
- Nothing is downloaded automatically. Each download requires an explicit command and confirmation.
- Do not commit dataset files, private data, access tokens or model weights to Git.
