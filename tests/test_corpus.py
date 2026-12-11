from app.corpus import build_corpus, load_curated

def test_all_structured_tables_and_figures_are_in_corpus():
    chunks = build_corpus()
    tables = [item for item in chunks if item["type"] == "table"]
    figures = [item for item in chunks if item["type"] == "figure"]
    assert len(tables) == 15
    assert len(figures) == 18

def test_worked_example_title_and_body_stay_together():
    chunks = build_corpus()
    example = next(item for item in chunks if "Worked Example: Reading a fitted model" in item["content"])
    assert "100 m2 house aged 20 years" in example["content"]
    assert "residual is +15" in example["content"]

def test_loan_figure_contains_full_decision_path():
    figures = load_curated()["figures"]
    loan = next(item for item in figures if item["label"] == "Figure 7.1.1")
    assert "Debt ratio above 0.45" in loan["description"]
    assert "Reject" in loan["description"]


def test_preface_and_contents_pages_are_indexed_too():
    chunks = build_corpus()
    preface = [item for item in chunks if item["page"] == 2 and item["type"] == "text"]
    contents = [item for item in chunks if item["page"] in {3, 4} and item["type"] == "text"]
    assert preface and "Prerequisites" in " ".join(item["content"] for item in preface)
    assert contents and "Unsupervised Learning" in " ".join(item["content"] for item in contents)
