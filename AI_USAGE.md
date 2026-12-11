# AI usage

NidusLab allows AI assistance for this assessment and asks me to explain how I used it. I used AI during development and have listed the work it contributed below.

## Tools and assistance I used

- **ChatGPT (OpenAI, GPT-6):** I used ChatGPT to read the assessment PDFs, plan the extraction and retrieval flow, generate much of the Python application, write calculation handlers and tests, revise the browser interface, diagnose failing tests, and draft project documentation. ChatGPT generated a substantial part of the implementation.
- **Context7:** I used Context7 to check current documentation for FastAPI lifespan handling, scikit-learn sparse feature pipelines, and PyMuPDF document extraction.
- **Gemini API:** I configured my Gemini API key in my local `.env` file and used Gemini for answer generation while running the application. It returned answers as expected during my manual check. I also ran the test suite and assessment evaluation with the key configured, but the 25 evaluation questions are handled by local structured-answer logic, Python calculation handlers, or the out-of-book filter before Gemini is called. Those results do not measure Gemini-generated answer quality. I did not use Gemini to generate the project code, and my API key is not included in the repository.
- **Local Python and browser tools:** I used these to build the index, run the tests and evaluation, check the HTTP endpoints, and inspect the browser interface in Chromium.
- **Writing and engineering guidance:** I used writing-style and engineering review guidance through ChatGPT to revise the documentation, work through test failures, inspect error paths, and review the interface.

## What I contributed and what AI generated

I supplied the assessment brief and reference PDFs, defined the requirements, reviewed the generated work, directed the improvement pass, and configured Gemini for a manual local run.

ChatGPT generated much of the implementation, including substantial parts of `app/`, the browser interface, the index and evaluation scripts, tests, figure descriptions, and Markdown documentation. It also proposed and made code changes while I worked through failing tests. I am not claiming that I manually wrote every part of the code. I am responsible for reviewing the project and being able to explain how its extraction, retrieval, calculation, and citation paths work.

## A technical choice I made

I considered replacing TF-IDF retrieval with a sentence-transformer model and a separate FAISS or Chroma store. I chose not to add those dependencies in this version. The corpus contains 133 chunks, and the sparse index builds locally and passed the 25-question assessment evaluation. A neural embedding model would add model downloads and runtime dependencies that were not needed for this test set. The trade-off is that TF-IDF depends more on shared vocabulary and may retrieve paraphrases less reliably. I have documented that limitation in the README and test report.

## An AI-generated mistake I found

The first softmax handler did not recognise the score-first wording used in the reference book. It expected formats such as `cat=2.0` or `cat 2.0`, but the book gives the score before the class name. The CAL-05 evaluation case exposed the issue. I changed the parser to accept both orders, and the regression test checks the cat, dog, and rabbit probabilities from the book. The fraud example exposed another parsing mistake: the first version confused the total number of fraudulent transactions with the true positives among the flagged transactions. I corrected that case and added a separate regression test.

I documented other problems I found during development, and the fixes I made, in `TEST_REPORT.md`.

## Gemini testing

I manually ran the application with Gemini configured and confirmed that it returned answers. I then ran `pytest -q` with the key configured: all 31 tests passed, with one Starlette deprecation warning. The automated tests do not send live requests to Gemini. I also ran `python scripts/run_evaluation.py`: all 25 questions passed, five in each category. None of those 25 questions reaches Gemini's answer-generation function. Text, table, and figure questions are answered by local structured handlers, calculations use Python, and out-of-book questions are rejected before Gemini is called. The 25/25 result checks those paths while Gemini is configured; it is not a Gemini answer-quality score. I have not yet run a separate benchmark that exercises Gemini generation across a set of questions.
