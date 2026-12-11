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

I extract all 48 pages and attach the physical PDF page number and section name to each prose chunk. The chunker splits prose at paragraph boundaries with a target size of about 1,600 characters. I keep a worked-example heading with its explanation and calculation. Tables, figures, and formula records remain separate units and are never split by the prose chunker.

I store the 15 tables as `columns` and `rows`. Their indexed text records each value beside its column name, preserving which value belongs to which heading. The 18 figure descriptions retain the caption, figure label, section, and page. I prepared these descriptions from the rendered PDF pages and captions, then saved them so the application can search them without a vision model at run time.

I use a `FeatureUnion` of word and character TF-IDF vectorizers. The fitted vectorizers, chunk records, and sparse matrix are saved as `vectorizer.joblib`, `chunks.json`, and `vectors.npz`. Cosine similarity ranks matching chunks. The search step also applies small boosts for source labels, captions, and query type.

`manifest.json` records a SHA-256 checksum for each index file and a fingerprint of the reference PDF used to build it. The application stops loading if a checksum or source fingerprint does not match. This prevents a damaged or stale index from being served without warning.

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
```

I designed the request model to reject blank questions, questions over 1,200 characters, and unknown fields. The answer service first checks for a supported calculation. If the question is not a calculation, it retrieves the closest chunks and checks relevance and vocabulary coverage. Known table and figure questions use deterministic handlers. Other supported questions can be sent to Gemini when a key is configured, with the retrieved passages as the permitted context. If Gemini fails or returns no text, the application uses the local evidence response.

The response contains `answer` and `sources`. Each source includes the section, physical PDF page, type, and label. The label is populated for tables and figures. When the book does not contain enough evidence, the application returns the fixed abstention answer and an empty source list.

## Calculation path

I run calculation recognition before optional LLM generation. The Python handlers parse the values, check that they are valid, apply a formula or worked example from the book, and return the intermediate working with its source. The current handlers cover the house-price model, sigmoid, Bayes example, fraud precision and recall, and softmax.

## Runtime and safety

- I read the Gemini key from `GEMINI_API_KEY`. I keep it in my local `.env` file and do not commit it or return it through the API.
- Provider errors and malformed responses use the local evidence fallback. Logs record only the exception type, not the key, prompt, or provider response body.
- I call Gemini only after retrieval and relevance checks. Recognised calculations and known table or figure questions are handled locally before any Gemini call.
- The health endpoint returns a general index error rather than a local file path.
- I exclude the reference PDF and generated index from the GitHub source archive. A fresh setup adds the PDF locally and rebuilds the index.
- Joblib index files should only be loaded when created by this project or obtained from a trusted source.
