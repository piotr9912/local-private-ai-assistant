# Folio | Local Private AI Assistant

A Polish-language document workspace for reviewing financial procedures. Find the exact passage first, then optionally ask a locally hosted language model for a cited answer. The three example documents are fictional.

[Windows guide in Polish](START_PL.md) · [Ollama](https://ollama.com/download/windows)

## Quick start

Use Python 3.12–3.14. On Windows double-click **start_windows.bat**. Alternatively, in a virtual environment at the project root run

```sh
python -m pip install -r requirements.txt
python -m folio
```

Open the loopback address printed in the terminal if needed. Stop with Ctrl+C. The initial dependency installation and model downloads require internet access.

1. Choose **Wczytaj 3 przykłady**, then **Potwierdzenia FX**. The first excerpt should contain 15:30 CET and cite line 3.
2. Select the NAV document and repeat the FX search. Expect no match in keyword mode.
3. Return to **Wszystkie dokumenty** and try **Odchylenie NAV**. Verify the 0,25% threshold in the source.
4. For semantic retrieval and generation, start Ollama and download the local models.

```sh
ollama pull qwen2.5:3b
ollama pull embeddinggemma
```

Choose **Lokalne AI**, then ask the FX question again. Compare every claim against the numbered excerpts. Each request is independent. There is no conversation memory.

## How it works

- FastAPI serves bundled HTML, CSS and JavaScript from a random IPv4 loopback port. No external frontend assets.
- UTF-8 TXT/MD files split by line and text PDFs by page. Longer blocks split every 850 characters. Each fragment keeps its source label. Byte-identical files are deduplicated.
- **Wyszukiwanie** ranks by the share of unique non-stopword query tokens found in each fragment. It makes no model calls.
- **Lokalne AI** uses Ollama on 127.0.0.1 port 11434. The selected scope is embedded on demand. SQLite stores extracted text and normalized vectors with the embedding model digest. A changed digest invalidates the cache. Python scans the vectors with exact cosine similarity.
- Fragments below 0.35 cosine similarity are skipped. The remaining score is 80% cosine and 20% lexical overlap. The top three positive matches enter the Qwen prompt. This threshold is illustrative and needs calibration on representative questions.
- Drafts missing a valid numeric reference or containing out-of-range numeric references are withheld. A reference check cannot establish factual accuracy. Documents are untrusted input. The assistant has no tool execution or write access through the model.

## Data handling and limits

The default database is ~/.folio20/library.sqlite. Set FOLIO_DB to change the path. Deleting a document removes its stored chunks and vectors. Original files remain untouched. The app does not persist questions or answers. SQLite is **unencrypted**. The API has no user authentication. Keep the service on loopback and use trusted, non-sensitive test files only. Local software and backups may retain data. Review Ollama's own configuration and logs separately. To disable its cloud features see the [Ollama FAQ](https://docs.ollama.com/faq).

Maximum 2 MB, 80,000 extracted characters, 50 PDF pages and 300 fragments per document. Maximum 600 fragments per library. Scans require external OCR. Encrypted PDFs are unsupported. Reading order in complex tables can be inaccurate. This small, single-user prototype is intended for demonstration.

## Tests

```sh
python -m unittest -v
python -m tests.live
```

CI runs the first command on Windows and Ubuntu using simulated model responses. The optional second command requires both local models. It builds a temporary collection, asks for the FX escalation time and checks for 15:30 in the answer and evidence. Inspect the returned wording and citation manually.
