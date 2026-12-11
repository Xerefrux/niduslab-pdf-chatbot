The supplied MP4 is a narrated slide walkthrough built from screenshots of the actual browser interface and responses returned by the local API. It is not a continuous screen recording.

# Demo script

Target length: 3 to 5 minutes.

## Opening

"This is my PDF chatbot for the NidusLab assessment. It is built with Python and FastAPI and answers from the supplied Machine Learning Essentials book. I focused on four things: preserving tables, making figures searchable, calculating with the book's formulas, and refusing questions the book cannot answer."

Show the home page and index status. Point out the counts for pages, tables and figure descriptions.

## Table question

Ask: "Which algorithms are slow to scale to big data?"

Open Table A.1.1. Point to the "Scales to big data" column and show that k-nearest neighbours and kernel SVM are marked slow. Explain that each table stays as columns and complete rows in the corpus, rather than being split into unrelated bits of text.

## Figure question

Ask: "Income above 40k, debt ratio 0.5. Approve?"

Open Figure 7.1.1. Follow the two branches: income above 40k is yes, and a debt ratio of 0.5 is above 0.45. The leaf is Reject. Explain that the figure is stored as a captioned description because it is drawn into the PDF page rather than supplied as a separate image.

## Calculation

Ask: "House-price model: 70 m², 5 years old. Price?"

Show the working: 40 + 2.1 × 70 - 1.5 × 5 = 179.5 thousand dollars, or $179,500. Explain that the calculation runs in Python using the formula from page 16.

## Unsupported question

Ask: "What is the current weather in Dhaka?"

Show the "I don't know" answer and the empty source list. Explain that a weak search match is not enough to answer a question that is outside the book.

## Close

Show the architecture overview. Explain the extraction, chunking, TF-IDF index, source checks, Python calculation handlers and optional Gemini adapter. The local assessment run uses the evidence mode because no Gemini key was supplied. Close with the test result: 25 assessment questions and 31 automated tests passed.
