# NidusLab PDF Chatbot

A Python and FastAPI application that answers questions from NidusLab's 48-page *Machine Learning Essentials* reference book. It keeps the original source page with every indexed record and returns the page, section, content type and table or figure label with each supported answer.

The assessment focuses on four cases that ordinary text-only PDF search can miss: table structure, facts drawn inside figures, calculations, and questions the book cannot answer. The project handles each case directly.

## What it includes

- `POST /ask` follows the request and response structure in the assessment.
- PyMuPDF extracts text from all 48 PDF pages.
- The 15 tables are stored as column names and complete rows. Search records keep each row with its headers.
- The 18 figures have saved descriptions with their caption, number, section, page and search terms. The descriptions are based on the visual pages in the supplied PDF, so a vision model is not needed at run time.
- Formula and worked-example records are indexed separately. Supported calculations run in Python.
- Local search uses word and character TF-IDF vectors, cosine similarity and source metadata boosts.
- Gemini generates answers for supported questions after local retrieval. The application can still run in local evidence mode when no API key is configured.
- The browser interface lets a reviewer open cited tables and figure descriptions.
- The evaluation set contains 25 questions: five each for text, tables, figures, calculations and out-of-book questions.

## Requirements

- Python 3.11 or newer.
- `Machine_Learning_Essentials.pdf`, supplied with the assessment.
- A Gemini API key is optional.

## Run locally

The full project archive includes the reference PDF and a built search index. The source-only archive excludes both. For a fresh clone or source-only archive, copy the PDF into `data/reference/` before building the index.

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python scripts/build_index.py --force
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`. The interactive API documentation is at `http://127.0.0.1:8000/docs`.

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
python scripts/build_index.py --force
uvicorn app.main:app --reload
```

### Docker

After placing the PDF in `data/reference/`, build the index on the host, then start the container:

```bash
python scripts/build_index.py --force
docker compose up --build
```

Docker configuration is included. Docker was not installed in the build environment, so the image and container were not tested.

## Gemini answer generation

The current demo setup uses Gemini for supported questions that are not already handled by the local calculation or structured table and figure logic. The application still has a local evidence fallback. To use Gemini, add your key to the local `.env` file:

```dotenv
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.8-flash
GEMINI_TIMEOUT_SECONDS=45
```

The key is read from the environment and sent in the `x-goog-api-key` header. Keep it in your local `.env` file. Never commit that file or paste the key into the repository. The adapter sends the question and up to six retrieved book passages to Gemini. It asks the model to answer from those passages only. If the request fails or returns no text, the application uses its local evidence answer instead.

The applicant has since configured a Gemini key locally and manually run the application in Gemini mode, reporting that it worked as expected. This was a manual smoke test. The committed 25-question evaluation was not rerun as a separate Gemini benchmark, so its 25/25 result must not be read as a Gemini accuracy score.

## API

Request:

```http
POST /ask
Content-Type: application/json
```

```json
{"question":"Which algorithms are slow to scale to big data?"}
```

Response:

```json
{
  "answer": "The table identifies the methods marked slow...",
  "sources": [
    {
      "section": "A.1 Algorithm Selection Guide",
      "page": 47,
      "type": "table",
      "label": "Table A.1.1"
    }
  ]
}
```

The page is the physical PDF page, numbered 1 to 48. `type` is `text`, `table`, `figure` or `formula`. `label` is the table or figure number, or an empty string for text and formula records. An unsupported question returns the fixed "I don't know" answer and an empty `sources` list.

Other endpoints:

- `GET /health` reports whether the index loaded, the chunk count and the answer mode.
- `GET /source/{table|figure}/{label}` returns the selected table or figure record.
- `GET /docs` opens FastAPI's interactive API reference.

Questions are limited to 1,200 characters by default. Requests with unknown fields are rejected.

## How the PDF is represented

### Text

PyMuPDF extracts each page in reading order. Text is cleaned and split at paragraph boundaries into chunks with a target size of about 1,600 characters. Page number and section are kept with each chunk. A worked-example heading is stored with the paragraph that contains its example, so a calculation is not separated from the context that explains it.

### Tables

`data/curated/tables.json` stores each table's caption, section, physical PDF page, columns, rows and search terms. Each row is also indexed as named column-value pairs. The original row and column structure remains available to the interface.

### Figures

The figures are embedded in the PDF pages, not supplied as separate image files. `data/curated/figures.json` contains 18 saved descriptions prepared from the rendered pages and captions. Each description is indexed with the figure label, section, page and search terms. The loan tree includes its branch conditions and leaf decisions. These descriptions are stored locally and do not require a vision API at question time.

### Formulas and calculations

`data/curated/formulas.json` contains the core formula records. `app/calculations.py` handles the house-price model, sigmoid, Bayes example, fraud precision and recall, and softmax. The handlers return the working and the relevant source. They check that the values parsed from a question are usable before calculating.

### Search index

Each chunk is represented by two TF-IDF feature sets:

- word unigrams and bigrams;
- character n-grams from three to five characters.

The vectors are stored as a sparse matrix. Query and chunk similarity is calculated with cosine similarity, with small boosts for matching source labels, captions and question type. A vocabulary coverage check helps reject unrelated questions before an answer is produced.

This is a local sparse-vector index built with scikit-learn and SciPy. It is not a dense sentence-transformer model and does not use FAISS or ChromaDB. That keeps the project small and avoids a model download or separate vector database. Paraphrases with little vocabulary overlap may rank less well than they would with a neural embedding model.

The generated index includes a manifest with checksums for its files and a fingerprint of the source PDF. If a file is corrupted or the PDF has changed, the application refuses to load the index and asks for a rebuild.

The vectorizer is stored with joblib. Only load index files generated by this project from a trusted source. Do not load arbitrary joblib files from unknown sources.

## Tests

For a source-only checkout, place the reference PDF in `data/reference/` and build the index first. Then run the unit and API tests:

```bash
python scripts/build_index.py --force
pytest -q
```

Run the assessment evaluation:

```bash
python scripts/run_evaluation.py
```

Rebuild the corpus and search index:

```bash
python scripts/build_index.py --force
```

The evaluation checks the expected answer terms and the source page, type and label for each question. It writes the observed answers and citations to `tests/evaluation_results.json`. The current results are in `TEST_REPORT.md`.

## Project layout

```text
app/                 FastAPI routes, answer logic, calculations and retrieval
 data/curated/       table rows, figure descriptions, formulas and page sections
 data/reference/     reference PDF location and placement note
 data/index/         generated vectorizer, sparse matrix and index manifest
scripts/              index builder, evaluation runner and demo video builder
tests/                API, calculation, corpus, retrieval and evaluation tests
web/                  browser interface
README.md
ARCHITECTURE.md
TEST_REPORT.md
AI_USAGE.md
```

The assessment PDF is not included in Git because NidusLab supplied it for this task without stating that it may be redistributed. The full local project archive contains the supplied PDF for convenience. The source-only archive leaves it out, so add the PDF locally before building an index.

## What has not been verified

- Gemini was manually smoke-tested by the applicant, but its accuracy across the 25-question evaluation has not been measured.
- Docker is configured but was not built or run in the available environment.
- TF-IDF search is less capable of matching distant paraphrases than a neural embedding model.
- Figure records are searchable descriptions, not image reproductions or pixel-level OCR.
- Calculation handlers cover the formulas and worked examples selected from this book. They are not a general mathematics engine.
- The 25-question evaluation is a small assessment benchmark. It does not establish accuracy for every question an interviewer might ask.
- The supplied demo is a narrated slide walkthrough made from 12 Chromium screenshots of the actual interface. The displayed answers and table or figure previews came from the running FastAPI service. It is not a continuous screen recording. The API was also tested separately over HTTP and with FastAPI's test client. The optional demo builder expects Playwright, Chromium at `/usr/bin/chromium`, FFmpeg and eSpeak on its host; none of these are app runtime dependencies.
- No GitHub repository was published, no external video link was created, and no assessment email was sent from this workspace.
