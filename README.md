# NidusLab PDF Chatbot

I built this Python and FastAPI application for the NidusLab AI Software Engineer Intern assessment. It answers questions using the 48-page *Machine Learning Essentials* reference book and returns source details with each supported answer, including the physical PDF page, section, content type, and table or figure label.

I focused on the parts of the assessment that need more than ordinary text extraction: preserving table rows, retrieving information shown in figures, calculating answers in Python, and refusing questions the book cannot answer.

## What I built

- `POST /ask` follows the request and response format specified in the assessment.
- PyMuPDF extracts text from all 48 PDF pages.
- I stored the 15 tables as column names and complete rows. Indexed table records keep each value beside its column heading.
- I added 18 saved figure descriptions with captions, figure numbers, sections, pages, and search terms. I prepared these descriptions from the rendered PDF pages, so the application does not need a vision model at question time.
- Formula and worked-example records are indexed separately. Python handlers calculate supported examples.
- Local retrieval uses word and character TF-IDF features, cosine similarity, and source metadata boosts.
- I integrated Gemini for answer generation after local retrieval. When Gemini is not configured or a request fails, the application can return a local evidence-based answer.
- The browser interface displays answers with their sources and lets a reader inspect cited table and figure records.
- I prepared a 25-question evaluation set with five questions each for text, tables, figures, calculations, and out-of-book questions.

## Requirements

- Python 3.11 or newer.
- `Machine_Learning_Essentials.pdf`, supplied with the assessment.
- A Gemini API key to use Gemini answer generation. The application can still run in local evidence mode without one.

## Run locally

The complete local project bundle includes the reference PDF and a built search index. I exclude both from the GitHub source archive. For a fresh clone, place the supplied PDF in `data/reference/` and build the index before starting the application.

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

Open `http://127.0.0.1:8000`. FastAPI's interactive API documentation is at `http://127.0.0.1:8000/docs`.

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

After placing the PDF in `data/reference/`, build the index on the host and start the container:

```bash
python scripts/build_index.py --force
docker compose up --build
```

I included Docker configuration, but I have not built or run the Docker image.

## Gemini answer generation

I currently use Gemini for supported questions that are not already handled by the local calculation or structured table and figure logic. To enable it, I put my API key in the local `.env` file:

```dotenv
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.8-flash
GEMINI_TIMEOUT_SECONDS=45
```

The application reads the key from the environment and sends it in the `x-goog-api-key` header. I keep the real key in my local `.env` file and do not commit that file or include the key in this repository. The Gemini adapter sends the question and up to six retrieved passages from the reference book, and instructs Gemini to answer from that material. If the request fails or Gemini returns no text, the application uses its local evidence answer instead.

I configured my Gemini API key locally and manually ran the application in Gemini mode. It returned answers as expected during that check. I also ran `pytest -q` and `python scripts/run_evaluation.py` with `GEMINI_API_KEY` configured. All 31 tests passed, and all 25 evaluation cases passed. The automated test suite does not send live requests to Gemini. None of the 25 evaluation questions reaches Gemini's answer-generation function: the text, table, and figure questions use local structured-answer handlers, the calculation questions use Python handlers, and the out-of-book questions are rejected before Gemini is called. The 25/25 result therefore records the project's local answer and abstention paths running with Gemini configured; it does not measure Gemini-generated answer quality. I have not run a separate benchmark made up of questions that invoke Gemini.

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

The `page` field is the physical PDF page, numbered 1 to 48. `type` is `text`, `table`, `figure`, or `formula`. `label` contains a table or figure number, or an empty string for text and formula records. When the book does not contain enough information to answer, the application returns its fixed "I don't know" response with an empty `sources` list.

Other endpoints:

- `GET /health` reports whether the index loaded, the chunk count, and the answer mode.
- `GET /source/{table|figure}/{label}` returns the selected table or figure record.
- `GET /docs` opens FastAPI's interactive API reference.

Questions are limited to 1,200 characters by default. Requests with unknown fields are rejected.

## How I represented the PDF

### Text

I used PyMuPDF to extract each page in reading order. The application cleans the text and splits it at paragraph boundaries into chunks with a target size of about 1,600 characters. Each chunk keeps its page number and section. A worked-example heading stays with the paragraph containing its example, so the calculation remains connected to the explanation.

### Tables

`data/curated/tables.json` stores each table's caption, section, physical PDF page, columns, rows, and search terms. I also index each row as named column-value pairs. The browser interface can retrieve the original row and column structure.

### Figures

The figures are embedded in the PDF pages rather than supplied as separate image files. I saved 18 descriptions in `data/curated/figures.json`, based on the rendered pages and captions. Each record includes its figure label, section, page, and search terms. The loan decision tree description includes its branch conditions and leaf decisions. These descriptions are stored locally and do not require a vision API at question time.

### Formulas and calculations

`data/curated/formulas.json` contains the formula records. In `app/calculations.py`, I added handlers for the house-price model, sigmoid, Bayes example, fraud precision and recall, and softmax. They return the calculation steps and relevant source. Before calculating, the handlers check that the values parsed from the question are usable.

### Search index

I represent each chunk with two TF-IDF feature sets:

- word unigrams and bigrams;
- character n-grams from three to five characters.

The vectors are stored as a sparse matrix. Query and chunk similarity is calculated with cosine similarity, with small boosts for matching source labels, captions, and question type. A vocabulary coverage check helps reject unrelated questions before an answer is produced.

This is a local sparse-vector index built with scikit-learn and SciPy. It is not a dense sentence-transformer model and does not use FAISS or ChromaDB. I chose this approach to keep the project small and avoid a model download or a separate vector database. The trade-off is that paraphrases with little vocabulary overlap may rank less well than they would with a neural embedding model.

The generated index includes a manifest with checksums for its files and a fingerprint of the source PDF. If a file is corrupted or the PDF has changed, the application refuses to load the index and asks for a rebuild.

The vectorizer is stored with joblib. Only load index files generated by this project or obtained from a trusted source. Do not load arbitrary joblib files from unknown sources.

## Tests

For a fresh source checkout, place the reference PDF in `data/reference/` and build the index first. Then run the unit and API tests:

```bash
python scripts/build_index.py --force
pytest -q
```

Run the assessment evaluation:

```bash
python scripts/run_evaluation.py
```

To rebuild the corpus and search index:

```bash
python scripts/build_index.py --force
```

The evaluation checks the expected answer terms and the source page, type, and label for each question. It writes the observed answers and citations to `tests/evaluation_results.json`. In my latest run, all 25 cases passed with `GEMINI_API_KEY` configured, but the cases exercise local handlers and do not measure Gemini generation. I recorded the results and the terminal warnings in `TEST_REPORT.md`.

## Project layout

```text
app/                 FastAPI routes, answer logic, calculations, and retrieval
data/curated/       table rows, figure descriptions, formulas, and page sections
data/reference/     reference PDF location and placement note
data/index/         generated vectorizer, sparse matrix, and index manifest
scripts/             index builder and evaluation runner
tests/               API, calculation, corpus, retrieval, and evaluation tests
web/                 browser interface
README.md
ARCHITECTURE.md
TEST_REPORT.md
AI_USAGE.md
```

I have not included the assessment PDF in the GitHub source archive because NidusLab supplied it for this task without stating that it may be redistributed. The complete local project bundle contains the supplied PDF for convenience. The source archive leaves it out, so add the PDF locally before building the index.

## What I have not verified

- I have not measured Gemini answer quality with a separate evaluation set that actually invokes Gemini generation.
- I have not built or run the Docker image.
- TF-IDF retrieval is more dependent on shared vocabulary than a neural embedding model and may miss distant paraphrases.
- Figure records are searchable descriptions, not image reproductions or pixel-level OCR.
- The calculation handlers cover selected formulas and worked examples from this book. They are not a general mathematics engine.
- The 25-question evaluation is a small assessment benchmark. It does not establish accuracy for every question an interviewer might ask.
