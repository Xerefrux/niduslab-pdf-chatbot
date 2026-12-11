# Live demo script

Target length: about 4 to 5 minutes. Record the running application with OBS or another screen recorder. This script assumes a Gemini API key is already set in the local `.env` file. Do not open or display `.env`, and do not reveal the key on screen.

## Before recording

1. Start the application with `uvicorn app.main:app --reload`.
2. Open the app at `http://127.0.0.1:8000`.
3. Open `http://127.0.0.1:8000/health` in another tab and confirm that `llm` is `gemini`. The response should also show the configured model name.
4. Return to the app. Keep the browser zoom and window size consistent throughout the recording.

If `/health` reports `local evidence mode`, stop here and check the local `.env` configuration before recording.

## Opening, 0:00 to 0:30

**Action:** Show the application home page, then briefly show the health response with the Gemini mode enabled. Do not show any environment variables or API key.

**Say:**

"This is my PDF question-answering application for the NidusLab assessment. It uses FastAPI and a local index built from the supplied Machine Learning Essentials book. The app retrieves relevant sections first, then uses Gemini to write an answer from that retrieved book content. It also keeps the source page and content type with the response."

## Gemini-generated answer, 0:30 to 1:20

**Action:** Return to the chatbot and ask:

`Explain how k-fold cross-validation works and why the scores from the folds are averaged.`

Wait for the response and show its source information.

**Say:**

"This question goes through retrieval and the Gemini answer-generation path. The model receives the relevant passages from the reference book as context. The response includes source details so the reader can check where the information came from."

## Table question, 1:20 to 2:00

**Action:** Ask:

`Which algorithms are slow to scale to big data?`

Open Table A.1.1 and point to the `Scales to big data` column.

**Say:**

"The table is stored with its original column names and complete rows. The answer identifies k-nearest neighbours and kernel SVM as slow to scale. Keeping the row structure avoids losing which value belongs to which column."

## Figure question, 2:00 to 2:40

**Action:** Ask:

`Income above 40k, debt ratio 0.5. Approve?`

Open Figure 7.1.1 and show the cited description.

**Say:**

"The figure is part of the PDF page, so I saved a searchable description with its figure number, section and page. The answer follows the tree: income above 40k takes the yes branch, and a debt ratio of 0.5 is above 0.45, which leads to Reject."

## Calculation, 2:40 to 3:20

**Action:** Ask:

`House-price model: 70 m², 5 years old. Price?`

Show the returned calculation and source.

**Say:**

"This calculation is handled in Python rather than asking the language model to do the arithmetic. The formula gives 40 plus 2.1 times 70 minus 1.5 times 5, which equals 179.5 thousand dollars, or 179,500 dollars."

## Out-of-book question, 3:20 to 3:50

**Action:** Ask:

`What is the current weather in Dhaka?`

Show the abstention answer and empty source list.

**Say:**

"The reference book does not contain current weather information, so the app declines to answer and returns no sources. The model is only given retrieved book passages, and the local relevance checks reject questions without enough evidence."

## Closing, 3:50 to 4:35

**Action:** Briefly show the project structure or `ARCHITECTURE.md`, then the test summary in `TEST_REPORT.md`.

**Say:**

"The application combines PDF extraction, a sparse TF-IDF search index, structured table and figure records, Python calculation handlers, and Gemini answer generation. The committed assessment benchmark passed 25 of 25 questions in the original local evidence-mode run, and the automated test suite passed 31 tests. I also ran the application locally with Gemini configured. That was a manual smoke test, not a separate 25-question Gemini benchmark."

Finish by returning to the chatbot home page.

## Recording notes

- Keep `.env` closed and never type the API key into the browser or terminal during the recording.
- Wait for each response to finish before moving to the next question.
- Keep at least one cited source visible for the Gemini, table and figure examples.
- The earlier supplied MP4 is a narrated slide walkthrough assembled from Chromium screenshots. A new OBS recording made with these steps is a live screen recording and should be described as such only after it has actually been recorded.
