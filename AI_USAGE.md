# AI usage

NidusLab allows AI assistance for this task and asks applicants to explain how they used it. This file records what was used and which parts were not verified.

## Tools used

- **ChatGPT (OpenAI, GPT-6):** read the assessment PDFs, designed the extraction and retrieval flow, generated most of the Python application, wrote calculation handlers and tests, revised the browser interface, and drafted the project documentation and demo script.
- **Context7:** checked the current documentation for FastAPI lifespan handling, scikit-learn sparse feature pipelines and PyMuPDF document extraction.
- **Gemini API:** the applicant configured a personal API key in the local `.env` file and used Gemini for answer generation while running the application. The applicant reports that the manual run worked as expected. The key is not included in the repository. This is runtime use of the chatbot, not a claim that Gemini wrote the project code.
- **Local Python and browser tools:** ran the index builder, tests, evaluation, HTTP checks and Chromium walkthrough.
- **Human-writing-style, engineering, Unslop and Impeccable skill guidance:** used to revise the prose, apply test-driven fixes, inspect failure paths and simplify the interface.

The PR Review Toolkit `silent-failure-hunter`, Code Simplifier and AI Research Skills plugins were not available as callable tools in this workspace. I did not claim to run them. I reviewed exception paths and source handlers directly, searched for unlogged catches and console prints, and manually refactored the main application modules. The Impeccable launcher was also absent, so its audit and polish guidance was applied by inspecting and testing the interface directly.

## What the AI wrote and what the applicant contributed

ChatGPT generated most of the implementation, including `app/`, the browser UI, index and evaluation scripts, tests, the figure descriptions and most of the Markdown documentation. It also made the code changes in response to the failing tests.

The applicant supplied the assessment brief and both PDFs, set the requirements, reviewed the work, directed the improvement pass and configured Gemini for a manual local run. This file does not claim that the applicant manually wrote the implementation. Before an interview, the applicant should read the source code, run the project locally and be able to explain the extraction, retrieval, calculation and citation paths.

## An approach I chose not to add

I considered replacing the TF-IDF index with a sentence-transformer model and a separate FAISS or Chroma store. I did not add those dependencies in this version. The corpus is 133 chunks, and the current sparse index is quick to build, runs locally and passed the 25-question assessment set. A neural embedding model would add model downloads and runtime dependencies that were not needed to pass the current test set. The trade-off is real: TF-IDF is more dependent on shared vocabulary and may retrieve paraphrases less reliably. The README and test report state this limitation.

## A mistake made by the AI and how it was found

The first softmax handler did not read the reference book's score-first wording. It expected labels such as `cat=2.0` or `cat 2.0`, but the book gives scores before class names. The CAL-05 evaluation case exposed the problem. The parser was changed to accept both orders, and the regression test now checks the book's cat, dog and rabbit probabilities. The fraud example also exposed a parsing mistake: the first version confused the total number of fraudulent transactions with the true positives among flagged transactions. That case was fixed and covered by a separate regression test.

Other problems found during development are listed in `TEST_REPORT.md` with the changes made for each one.

## Demo recording

The narration was generated with the local eSpeak text-to-speech utility. The MP4 is a narrated slide walkthrough made from 12 screenshots rendered by Chromium using the project's HTML, CSS and JavaScript. Its answers and table or figure previews came from response snapshots fetched from the running FastAPI service. It is not a continuous screen recording. The API was also tested separately over HTTP and with FastAPI's test client. The applicant later ran the app with Gemini configured, but did not report a full rerun of the 25-question benchmark in Gemini mode. The synthetic narration is not presented as the applicant's own voice.
