from app.calculations import calculate_from_book

def test_assessment_house_price_calculation():
    result = calculate_from_book("House-price model: 70 m², 5 years old. Price?")
    assert result is not None
    assert "$179,500" in result["answer"]

def test_sigmoid_at_zero():
    result = calculate_from_book("Calculate sigmoid for z = 0")
    assert result is not None
    assert "0.500000" in result["answer"]

def test_bayes_base_rate_example():
    result = calculate_from_book("1% prevalence, 95% detects it, 5% false positive rate: Bayes positive predictive value")
    assert result is not None
    assert "16.10%" in result["answer"]

def test_softmax_example():
    result = calculate_from_book("Calculate the softmax scores for cat 2.0, dog 1.0, rabbit 0.1")
    assert result is not None
    assert "cat 65.9%" in result["answer"]
