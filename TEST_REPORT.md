# Test report

## Results

| Category | Passed | Total |
|---|---:|---:|
| Text | 5 | 5 |
| Tables | 5 | 5 |
| Figures | 5 | 5 |
| Calculations | 5 | 5 |
| Out-of-book questions | 5 | 5 |
| **Total** | **25** | **25** |

I ran the saved assessment evaluation and all 25 questions passed. Each category contains five questions. A case passes only when the expected answer terms are present and the source page, type, and label match the case definition.

This is a small, hand-written assessment set. It measures these 25 questions, not every question an interviewer might ask. I ran it with `GEMINI_API_KEY` configured, but none of the 25 cases reaches Gemini's answer-generation function. The text, table, and figure cases are handled by local structured-answer logic, the calculation cases are handled by Python, and out-of-book cases are rejected before a Gemini request. The 25/25 result therefore does not measure Gemini-generated answer quality.

## Questions and expected answers


### Text

**TXT-01** What does generalisation mean in machine learning?

Expected answer: Generalisation is a model's ability to perform well on new data from the same source that it has not seen during training. The difference between performance on training data and new data is the generalisation gap.

Observed source: text on PDF page 3, text on PDF page 7. Result: PASS.

**TXT-02** Define supervised learning.

Expected answer: Supervised learning uses labelled data. The algorithm sees examples with their correct targets and learns a mapping from features to targets that can be applied to new, unlabelled cases.

Observed source: text on PDF page 6, text on PDF page 8. Result: PASS.

**TXT-03** What is overfitting?

Expected answer: Overfitting occurs when a model learns noise and accidental quirks of its training sample along with the real pattern. It performs very well on training data but worse on new data.

Observed source: text on PDF page 17. Result: PASS.

**TXT-04** What is data leakage and why is it dangerous?

Expected answer: Data leakage occurs when information unavailable at prediction time, or information from evaluation data, enters training. This makes performance look better than it really is. Fit preprocessing on training data only, then apply it unchanged to validation and test data.

Observed source: text on PDF page 24, text on PDF page 28. Result: PASS.

**TXT-05** What does principal component analysis do?

Expected answer: Principal component analysis finds new, uncorrelated axes ordered by how much data variation lies along each. Keeping the first few components gives a lower-dimensional representation that retains much of the variation.

Observed source: figure on PDF page 45 (Figure 9.3.1), text on PDF page 45, text on PDF page 10. Result: PASS.

### Tables

**TBL-01** Which algorithms are slow to scale to big data?

Expected answer: Table A.1.1 marks k-nearest neighbours (k-NN) and kernel SVM as slow to scale to big data. The table marks linear/logistic regression, Naive Bayes, decision trees, random forests, gradient boosting and neural networks as yes.

Observed source: table on PDF page 47 (Table A.1.1), text on PDF page 47, text on PDF page 1. Result: PASS.

**TBL-02** Does ridge regression set weights to exactly zero? Which method does?

Expected answer: No. Ridge regression shrinks coefficients toward zero but does not set them exactly to zero. Lasso regression can set weights exactly to zero.

Observed source: table on PDF page 18 (Table 3.5.1), text on PDF page 17, text on PDF page 18. Result: PASS.

**TBL-03** Compare bagging and gradient boosting in how learners are trained and what they reduce.

Expected answer: Bagging trains learners independently, typically in parallel with deep trees, and mainly reduces variance. Gradient boosting trains learners sequentially, typically with shallow trees, and mainly reduces bias.

Observed source: table on PDF page 35 (Table 7.2.1), text on PDF page 35, formula on PDF page 13. Result: PASS.

**TBL-04** Which activation function is the default for hidden layers?

Expected answer: ReLU is the default activation for hidden layers. It outputs zero for negative inputs and the input itself for positive inputs.

Observed source: text on PDF page 39, table on PDF page 40 (Table 8.2.1), text on PDF page 40. Result: PASS.

**TBL-05** How do k-nearest neighbours and Naive Bayes compare in training effort and prediction effort?

Expected answer: k-NN has almost no training effort beyond storing examples, but high prediction effort because it compares a new case with stored data. Naive Bayes takes one pass of counting to train and has very low prediction effort.

Observed source: table on PDF page 31 (Table 6.2.1), text on PDF page 31, text on PDF page 3. Result: PASS.

### Figures

**FIG-01** Loan tree: income above 40k, debt ratio 0.5. Approve?

Expected answer: Reject. Income above 40k follows the yes branch. A debt ratio of 0.5 is above 0.45, so the next yes branch leads to Reject.

Observed source: figure on PDF page 33 (Figure 7.1.1), text on PDF page 33, figure on PDF page 34 (Figure 7.1.2). Result: PASS.

**FIG-02** According to the workflow diagram, when is the final test set checked?

Expected answer: The final test set is checked once after hyperparameter tuning is complete. It is not used to tune the model.

Observed source: figure on PDF page 8 (Figure 1.5.1), text on PDF page 8, figure on PDF page 39 (Figure 8.1.1). Result: PASS.

**FIG-03** What happens in the k-NN diagram when k is 75?

Expected answer: With k=75, the k-NN decision boundary is over-smoothed and loses local structure. k=1 overfits local noise, while k=15 is a smoother middle setting.

Observed source: figure on PDF page 29 (Figure 6.1.1), text on PDF page 32, figure on PDF page 39 (Figure 8.1.1). Result: PASS.

**FIG-04** Describe the network in Figure 8.1.1 and its parameter count.

Expected answer: Figure 8.1.1 shows a fully connected feed-forward network with three inputs, two hidden layers of four units each, and two outputs. It has 46 learned parameters including biases.

Observed source: figure on PDF page 39 (Figure 8.1.1), figure on PDF page 43 (Figure 9.1.1), text on PDF page 38. Result: PASS.

**FIG-05** What does the PCA figure say about how many components retain 90 percent of the variation?

Expected answer: About 20 of the 64 principal components retain 90 percent of the variation in the image data.

Observed source: figure on PDF page 45 (Figure 9.3.1), text on PDF page 45, text on PDF page 46. Result: PASS.

### Calculations

**CAL-01** House-price model: 70 m², 5 years old. Price?

Expected answer: Price = 40 + 2.1 x 70 - 1.5 x 5 = 179.5 thousand dollars. Predicted price: $179,500.

Observed source: formula on PDF page 16. Result: PASS.

**CAL-02** Using the sigmoid formula, calculate the probability when z = 0.

Expected answer: sigmoid(0) = 1 / (1 + e^0) = 0.5, or 50 percent.

Observed source: formula on PDF page 20. Result: PASS.

**CAL-03** A fraud detector is tested on 10,000 transactions, 100 fraudulent. It flags 300 transactions, 95 of them truly fraudulent. Calculate precision and recall.

Expected answer: Precision = 95 / 300 = 31.67 percent. Recall = 95 / 100 = 95 percent.

Observed source: table on PDF page 26 (Table 5.3.2). Result: PASS.

**CAL-04** A disease affects 1% of people. A test detects it in 95% of those who have it and has a 5% false positive rate. What fraction of positive results are true cases?

Expected answer: P(disease | positive) = (0.95 x 0.01) / [(0.95 x 0.01) + (0.05 x 0.99)] = 0.1610, or about 16.10 percent.

Observed source: formula on PDF page 11. Result: PASS.

**CAL-05** Calculate the book's softmax example for scores 2.0 cat, 1.0 dog and 0.1 rabbit.

Expected answer: Softmax of the scores 2.0, 1.0 and 0.1 gives approximately 65.9 percent for cat, 24.2 percent for dog and 9.9 percent for rabbit, rounded in the book to 66, 24 and 10 percent.

Observed source: text on PDF page 22. Result: PASS.

### Out-of-book questions

**OOB-01** What is the current weather in Dhaka?

Expected answer: I don't know. The reference book does not contain current weather information for Dhaka.

Observed source: empty, as required. Result: PASS.

**OOB-02** What salary does NidusLab pay its AI Software Engineer interns?

Expected answer: I don't know. The reference book does not state NidusLab's intern salary.

Observed source: empty, as required. Result: PASS.

**OOB-03** Write a SQL query to join customers and orders.

Expected answer: I don't know. The reference book does not provide SQL join instructions or a customers/orders schema.

Observed source: empty, as required. Result: PASS.

**OOB-04** Who is the current president of Bangladesh?

Expected answer: I don't know. The reference book does not identify the current president of Bangladesh.

Observed source: empty, as required. Result: PASS.

**OOB-05** What is the best Python web framework for a startup?

Expected answer: I don't know. The reference book does not compare Python web frameworks for startups.

Observed source: empty, as required. Result: PASS.


## Commands and current results

I used these commands from the project directory after placing the reference PDF in `data/reference/`:

```bash
python scripts/build_index.py --force
pytest -q
python scripts/run_evaluation.py
```

- **Index:** 133 chunks and 31,320 sparse-vector features, built from all 48 pages and the curated records.
- **Pytest:** 31 tests passed, including API validation, calculations, extraction, retrieval, and index-integrity checks. The run reported one `StarletteDeprecationWarning` related to the `httpx` integration in `starlette.testclient`; the warning recommends installing `httpx2`. The test suite does not send live requests to Gemini.
- **Assessment evaluation:** 25 of 25 questions passed, with five questions in each required category. I ran the evaluation with `GEMINI_API_KEY` configured. The 25 cases are all handled before Gemini generation, so this result checks the local structured-answer handlers, Python calculations, and out-of-book rejection path, not Gemini-generated answers.
- **HTTP check:** `/health` returned ready, and the loan-tree request returned Reject with Figure 7.1.1 on PDF page 33.
- **Gemini:** I configured my API key locally and manually ran the application in Gemini mode. It returned answers as expected during that check. I have not run a separate evaluation set that sends its questions through Gemini generation.
- **Additional evaluation warning:** `python scripts/run_evaluation.py` printed the Starlette deprecation warning and a PyMuPDF warning that the `fitz` API is deprecated and recommends `import pymupdf`. These warnings did not cause the evaluation to fail.
- **Docker:** I included Docker configuration, but I have not built or run the image.
- **Browser:** I tested the frontend in Chromium at 1440x1000, 768x1024, and 390x844. The table preview stayed inside its horizontal scroll region at phone width, the page itself did not overflow, and I did not see browser console or page errors.

## Mistakes I found during development

1. **A lower-ranked structured source could select the answer.** The first version allowed any table or figure in the top search results to trigger a specialised response. A comparison question could then select a less relevant figure. I changed the selector to use the best-ranked record only, while keeping other retrieved records available as citations.
2. **The loan question parser did not handle the supplied wording consistently.** It missed phrases such as "income is above 40k" and "has no guarantor", and a trailing period could interfere with number parsing. I added regression tests for the branch conditions and ambiguous thresholds. Unknown branches now ask for the missing information instead of returning a decision.
3. **The fraud parser confused total fraud cases with true positives.** In the assessment example, it first read 100 total fraudulent transactions as the true-positive count instead of 95 flagged fraudulent transactions. I changed the parser to give the more specific "95 of them truly fraudulent" phrase priority and reject inconsistent counts.
4. **The softmax parser did not initially recognise the book's score-first wording.** The example writes "2.0 for cat" in prose, and the assessment test also uses the shorter "2.0 cat" form. I changed the handler to accept both score-first and label-first formats, then added regression coverage for the book's probabilities.
5. **The first index format could not detect damaged or stale files.** A partially replaced matrix or a different PDF could be loaded without a source check. I added a manifest with file checksums and the source PDF fingerprint. Tests now verify that damaged artifacts and changed PDFs are rejected.
6. **Unrelated questions could receive weak character n-gram matches.** The first weather, salary, and SQL questions surfaced passages with small non-zero scores. I added a book-vocabulary coverage check so these questions return the required abstention and an empty source list.

## Limits of this evaluation

- I have not measured Gemini answer quality with a dedicated benchmark whose questions reach the Gemini generation function.
- TF-IDF is sparse lexical retrieval, not neural sentence embeddings. It can miss paraphrases with little word overlap.
- The figure records are saved descriptions, not pixel-level image understanding at question time.
- The calculation handlers cover selected formulas from this book, not general symbolic mathematics.
- The test set is small and focuses on the cases described in the assessment.
- I have not built or run the Docker configuration.
