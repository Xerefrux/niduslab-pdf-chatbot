# Architecture

## PDF ingestion

```mermaid
flowchart TD
    A[Reference PDF, 48 pages] --> B[PyMuPDF page extraction]
    B --> C[Paragraph based text chunks]
    D[15 structured tables] --> G[Searchable corpus]
    E[18 figure descriptions] --> G
    F[Formula and worked example records] --> G
    C --> G
    G --> H[Word and character TF-IDF]
    H --> I[Cosine similarity sparse matrix]
    G --> J[chunks.json]
    I --> K[Persisted local index]
    J --> K
    K --> L[Checksum and PDF fingerprint manifest]
```

The ingestion step extracts all 48 pages and attaches a physical PDF page number and section name to each prose chunk. Prose is split at paragraph boundaries with a target size of about 1,600 characters. A worked-example heading stays with its explanation and calculation. Tables, figures and formula records are separate units and are never split by the prose chunker.

The 15 tables remain structured as `columns` and `rows`. Their indexed text also records each value beside its column name. This preserves which value belongs to which heading. The 18 figure descriptions retain the caption, figure label, section and page. The figure descriptions were prepared from the rendered PDF pages and captions, then saved so the app can search them without a vision model at run time.

The index uses a `FeatureUnion` of word and character TF-IDF vectorizers. The fitted vectorizers, chunk records and sparse matrix are saved as `vectorizer.joblib`, `chunks.json` and `vectors.npz`. Cosine similarity ranks matching chunks. The search step also applies small boosts for source labels, captions and query type.

`manifest.json` records a SHA-256 checksum for each index file and a fingerprint of the reference PDF used to build it. Loading stops when a checksum or source fingerprint does not match. This avoids serving a damaged or stale index without warning.

## Question answering

```mermaid
flowchart TD
    A[POST /ask] --> B[Pydantic request validation]
    B --> C[Python calculation handlers]
    C -->|Recognised calculation| D[Return working and source]
    C -->|Not a calculation| E[Retrieve top matching chunks]
    E --> F[Book vocabulary and relevance checks]
    F -->|Not enough evidence| G[I do not know, empty sources]
    F -->|Evidence found| H{Known table or figure question?}
    H -->|Yes| I[Structured answer from saved record]
    H -->|No| J{Gemini key configured?}
    J -->|Yes| K[Gemini receives retrieved passages only]
    J -->|No or request fails| L[Local evidence answer]
    I --> M[Attach source metadata]
    K --> M
    L --> M
    D --> N[JSON response]
    G --> N
    M --> N
```

The request model rejects blank questions, questions over 1,200 characters, and unknown fields. The answer service first checks for a supported calculation. Otherwise it retrieves the closest chunks and checks relevance and vocabulary coverage. Known table and figure questions use deterministic handlers. Other supported questions can be passed to Gemini when a key is configured, with the retrieved passages as the only permitted context. If Gemini fails or returns no text, the local evidence response is used.

The response contains `answer` and `sources`. Each source includes the section, physical PDF page, type and label. The label is populated for tables and figures. A question without enough evidence receives the fixed abstention answer and an empty source list.

## Calculation path

Calculation requests are recognised before optional LLM generation. The Python handlers parse the values, check that the parsed values are valid, apply a formula or example from the book, and return the intermediate working with its source. The current handlers cover the house-price model, sigmoid, Bayes example, fraud precision and recall, and softmax.

## Runtime and safety

- The Gemini key is read from `GEMINI_API_KEY`. It belongs in the local `.env` file and must not be committed or returned by the API. The applicant uses a locally configured key for the current demo run.
- Provider errors and malformed responses use the local evidence fallback. Logs record only the exception type, not the key, prompt or provider body.
- Gemini is used only after retrieval and the relevance checks. Recognised calculations and known table or figure questions are answered by the local handlers before the Gemini call.
- The health endpoint returns a general index error rather than a local file path.
- The reference PDF and generated index are excluded from the source archive's Git contents. A fresh setup adds the PDF and rebuilds the index.
- Joblib index files should only be loaded when created by this project or obtained from a trusted source.
