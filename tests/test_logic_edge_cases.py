from app.answering import AnswerService
from app.calculations import calculate_bayes_test, calculate_fraud_metrics, calculate_softmax_example
from app.retrieval import LocalVectorStore


def _answer_service() -> AnswerService:
    store = LocalVectorStore()
    store.load()
    return AnswerService(store)


def test_loan_tree_understands_income_is_above_forty_thousand():
    answer = _answer_service()._answer_structured(
        "Loan tree: income is above 40k, debt ratio 0.5. Approve?",
        [{"label": "Figure 7.1.1"}],
    )

    assert answer is not None
    assert "Income above 40k: yes" in answer
    assert "decision-tree leaf is **Reject**" in answer


def test_loan_tree_does_not_treat_above_thirty_thousand_as_above_forty_thousand():
    answer = _answer_service()._answer_structured(
        "Loan tree: income above 30k, debt ratio 0.5. Approve?",
        [{"label": "Figure 7.1.1"}],
    )

    assert answer is not None
    assert "Income above 40k: yes" not in answer
    assert "decision-tree leaf is **Reject**" not in answer


def test_loan_tree_uses_guarantor_when_income_is_not_above_threshold():
    answer = _answer_service()._answer_structured(
        "Loan tree: income is $35,000 and the applicant has a guarantor. Approve?",
        [{"label": "Figure 7.1.1"}],
    )

    assert answer is not None
    assert "Has guarantor: yes" in answer
    assert "decision-tree leaf is **Approve**" in answer


def test_loan_tree_rejects_low_income_without_a_guarantor():
    answer = _answer_service()._answer_structured(
        "Loan tree: income is $35,000 and the applicant has no guarantor. Approve?",
        [{"label": "Figure 7.1.1"}],
    )

    assert answer is not None
    assert "Has guarantor: no" in answer
    assert "decision-tree leaf is **Reject**" in answer


def test_softmax_uses_scores_from_the_question():
    result = calculate_softmax_example(
        "Calculate softmax for cat=4, dog=3, rabbit=2."
    )

    assert result is not None
    assert "cat 66.5%" in result["answer"]
    assert "dog 24.5%" in result["answer"]
    assert "rabbit 9.0%" in result["answer"]


def test_bayes_handler_rejects_percentages_outside_valid_range():
    result = calculate_bayes_test(
        "Bayes test: prevalence 110%, detects 95%, false positive rate 5%."
    )

    assert result is None


def test_fraud_handler_rejects_more_true_positives_than_flagged_cases():
    result = calculate_fraud_metrics(
        "A fraud detector flags 20 transactions, 30 of them truly fraudulent, "
        "and there are 40 actual fraud cases. Calculate precision and recall."
    )

    assert result is None


def test_fraud_handler_distinguishes_total_fraud_cases_from_true_positives():
    result = calculate_fraud_metrics(
        "A fraud detector is tested on 10,000 transactions, 100 fraudulent. "
        "It flags 300 transactions, 95 of them truly fraudulent. "
        "Calculate precision and recall."
    )

    assert result is not None
    assert "31.67%" in result["answer"]
    assert "95.00%" in result["answer"]


def test_softmax_reads_scores_written_before_class_names():
    result = calculate_softmax_example(
        "Calculate the book's softmax example for scores 2.0 cat, 1.0 dog and 0.1 rabbit."
    )

    assert result is not None
    assert "cat 65.9%" in result["answer"]
    assert "dog 24.2%" in result["answer"]
    assert "rabbit 9.9%" in result["answer"]
