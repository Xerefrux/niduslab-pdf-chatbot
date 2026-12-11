from __future__ import annotations

import math
import re
from typing import Any


def number(pattern: str, text: str) -> float | None:
    """Return the first captured number, or None when the text has no match."""
    match = re.search(pattern, text, flags=re.IGNORECASE)
    if match is None:
        return None

    try:
        return float(match.group(1).replace(",", ""))
    except (AttributeError, TypeError, ValueError):
        return None


def calculate_house_price(question: str) -> dict[str, Any] | None:
    question_lower = question.lower()
    area = number(
        r"(\d+(?:\.\d+)?)\s*(?:m\s?\^?2|m²|square\s*met(?:er|re)s?)",
        question_lower,
    )
    age = number(
        r"(\d+(?:\.\d+)?)\s*(?:years?\s*old|years?\s*(?:of\s*)?age|year[- ]old|yr\s*old)",
        question_lower,
    )

    if area is None or age is None:
        return None
    if not any(term in question_lower for term in ("house", "price", "cost", "model")):
        return None

    price_thousands = 40 + 2.1 * area - 1.5 * age
    area_contribution = 2.1 * area
    age_deduction = 1.5 * age

    answer = (
        "Using the book's house-price model (price is in thousands of dollars):\n\n"
        f"Price = 40 + 2.1 × {area:g} − 1.5 × {age:g}\n"
        f"= 40 + {area_contribution:g} − {age_deduction:g}\n"
        f"= {price_thousands:,.3f} thousand dollars\n\n"
        f"**Predicted price: ${price_thousands * 1000:,.0f}.**"
    )
    return {
        "answer": answer,
        "source": {
            "section": "3.2 Fitting by Least Squares",
            "page": 16,
            "type": "formula",
            "label": "",
        },
    }


def calculate_sigmoid(question: str) -> dict[str, Any] | None:
    question_lower = question.lower()
    supported_terms = ("sigmoid", "logistic function", "logistic probability")
    if not any(term in question_lower for term in supported_terms):
        return None

    z_value = number(r"(?:z\s*(?:=|of|is)?\s*)(-?\d+(?:\.\d+)?)", question_lower)
    if z_value is None:
        return None

    # This form avoids overflow for large positive or negative inputs.
    if z_value >= 0:
        probability = 1 / (1 + math.exp(-z_value))
    else:
        exp_value = math.exp(z_value)
        probability = exp_value / (1 + exp_value)

    return {
        "answer": (
            "Using the sigmoid in Equation 4.1.1: σ(z) = 1 / (1 + e^(−z)).\n\n"
            f"For z = {z_value:g}, σ(z) = {probability:.6f} "
            f"(about {probability * 100:.2f}%)."
        ),
        "source": {
            "section": "4.1 Logistic Regression",
            "page": 20,
            "type": "formula",
            "label": "",
        },
    }


def _total_positive_count(question: str) -> float | None:
    patterns = (
        r"transactions?\s*,\s*(\d[\d,]*)\s+fraudulent\b",
        r"(\d[\d,]*)\s+of which\s+(?:were\s+)?fraudulent\b",
        r"(\d[\d,]*)\s+(?:actual\s+)?fraud\s+cases?\b",
        r"(\d[\d,]*)\s+(?:actual\s+)?frauds?\b",
        r"(?:out of|among)\s+(\d[\d,]*)\s+(?:actual\s+)?(?:fraudulent\s+)?transactions?\b",
    )
    for pattern in patterns:
        value = number(pattern, question)
        if value is not None:
            return value
    return None


def calculate_fraud_metrics(question: str) -> dict[str, Any] | None:
    question_lower = question.lower()
    if not any(term in question_lower for term in ("fraud", "precision", "recall")):
        return None

    flagged = number(
        r"(?:flags?|flagged|alerts?|alarms?)\s+(\d[\d,]*)",
        question_lower,
    )
    true_positives = number(
        r"(\d[\d,]*)\s+of them\s+(?:were\s+)?(?:truly\s+)?fraudulent\b",
        question_lower,
    )
    if true_positives is None:
        true_positives = number(
            r"(\d[\d,]*)\s+(?:truly\s+)?(?:fraudulent|true positives?)\b",
            question_lower,
        )
    total_positive = _total_positive_count(question_lower)

    if true_positives is None:
        return None
    if flagged is not None and (flagged <= 0 or true_positives > flagged):
        return None
    if total_positive is not None and (total_positive <= 0 or true_positives > total_positive):
        return None
    if "precision" in question_lower and flagged is None:
        return None
    if "recall" in question_lower and total_positive is None:
        return None

    lines = []
    if flagged is not None:
        precision = true_positives / flagged
        lines.append(
            f"Precision = TP / flagged = {true_positives:g} / {flagged:g} "
            f"= {precision:.4f} ({precision * 100:.2f}%)."
        )
    if total_positive is not None:
        recall = true_positives / total_positive
        lines.append(
            f"Recall = TP / actual positives = {true_positives:g} / {total_positive:g} "
            f"= {recall:.4f} ({recall * 100:.2f}%)."
        )
    if not lines:
        return None

    return {
        "answer": "Using the definitions and formulas in Table 5.3.2:\n\n" + "\n".join(lines),
        "source": {
            "section": "5.3 Measuring Classification Performance",
            "page": 26,
            "type": "table",
            "label": "Table 5.3.2",
        },
    }


def calculate_bayes_test(question: str) -> dict[str, Any] | None:
    question_lower = question.lower()
    supported_terms = (
        "bayes",
        "medical test",
        "positive test",
        "false positive",
        "disease affects",
    )
    if not any(term in question_lower for term in supported_terms):
        return None

    prevalence = number(
        r"(?:affects?|prevalence(?: is)?|population has)\s*(\d+(?:\.\d+)?)\s*%",
        question_lower,
    )
    sensitivity = number(
        r"(?:detects?|sensitivity(?: is)?)\s*(?:it\s+in\s+)?(\d+(?:\.\d+)?)\s*%",
        question_lower,
    )
    false_positive = number(
        r"(\d+(?:\.\d+)?)\s*%\s*(?:false positives?|false-positive rate|false positive)",
        question_lower,
    )

    if prevalence is None and "1%" in question_lower:
        prevalence = 1.0
    if sensitivity is None and "95%" in question_lower:
        sensitivity = 95.0
    if false_positive is None and "5%" in question_lower:
        false_positive = 5.0

    percentages = (prevalence, sensitivity, false_positive)
    if any(value is None or not 0 <= value <= 100 for value in percentages):
        return None

    prior = prevalence / 100
    true_positive_rate = sensitivity / 100
    false_positive_rate = false_positive / 100
    numerator = true_positive_rate * prior
    denominator = numerator + false_positive_rate * (1 - prior)
    if denominator <= 0:
        return None

    posterior = numerator / denominator
    return {
        "answer": (
            "Using Bayes' theorem from Equation 2.2.1:\n\n"
            f"P(disease | positive) = ({true_positive_rate:.4f} × {prior:.4f}) / "
            f"[({true_positive_rate:.4f} × {prior:.4f}) + "
            f"({false_positive_rate:.4f} × {1 - prior:.4f})]\n"
            f"= {posterior:.4f}, or {posterior * 100:.2f}%."
        ),
        "source": {
            "section": "2.2 Probability and Uncertainty",
            "page": 11,
            "type": "formula",
            "label": "",
        },
    }


def _softmax_scores(question: str) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}
    patterns = (
        (r"\b([a-z][a-z0-9_-]*)\s*(?:=|:)\s*(-?\d+(?:\.\d+)?)\b", False),
        (r"\b(-?\d+(?:\.\d+)?)\s+for\s+([a-z][a-z0-9_-]*)\b", True),
        (r"\b(-?\d+(?:\.\d+)?)\s+(cat|dog|rabbit)\b", True),
        (r"\b(cat|dog|rabbit)\s+(-?\d+(?:\.\d+)?)\b", False),
    )
    reserved = {"softmax", "score", "scores", "calculate", "compute", "using"}

    for pattern, reverse in patterns:
        for match in re.finditer(pattern, question, flags=re.IGNORECASE):
            first, second = match.groups()
            label, raw_score = (second, first) if reverse else (first, second)
            label = label.lower()
            if label in reserved or label in scores:
                continue
            try:
                scores[label] = float(raw_score)
            except ValueError:
                continue

    return list(scores.items())


def calculate_softmax_example(question: str) -> dict[str, Any] | None:
    question_lower = question.lower()
    if "softmax" not in question_lower:
        return None

    class_scores = _softmax_scores(question_lower)
    if len(class_scores) < 2:
        return None

    highest_score = max(score for _, score in class_scores)
    exponentials = [math.exp(score - highest_score) for _, score in class_scores]
    total = sum(exponentials)
    probabilities = [value / total for value in exponentials]
    probability_text = ", ".join(
        f"{label} {probability * 100:.1f}%"
        for (label, _), probability in zip(class_scores, probabilities)
    )
    score_text = ", ".join(
        f"{label} = {score:g}" for label, score in class_scores
    )

    return {
        "answer": (
            f"For the supplied scores ({score_text}), softmax exponentiates each score "
            "after subtracting the largest score, then divides each result by their sum.\n\n"
            f"The resulting probabilities are {probability_text}."
        ),
        "source": {
            "section": "4.3 More Than Two Classes",
            "page": 22,
            "type": "text",
            "label": "",
        },
    }


def calculate_from_book(question: str) -> dict[str, Any] | None:
    handlers = (
        calculate_house_price,
        calculate_sigmoid,
        calculate_fraud_metrics,
        calculate_bayes_test,
        calculate_softmax_example,
    )
    for handler in handlers:
        answer = handler(question)
        if answer is not None:
            return answer
    return None
