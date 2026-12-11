from fastapi.testclient import TestClient
from app.main import app

def test_health_is_ready():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"
        assert response.json()["indexed_chunks"] > 0

def test_empty_question_is_rejected():
    with TestClient(app) as client:
        response = client.post("/ask", json={"question":"   "})
        assert response.status_code == 422

def test_exact_api_response_shape():
    with TestClient(app) as client:
        response = client.post("/ask", json={"question":"Does ridge regression set weights exactly to zero?"})
        assert response.status_code == 200
        assert set(response.json()) == {"answer", "sources"}
        assert response.json()["sources"][0]["label"] == "Table 3.5.1"

def test_out_of_book_returns_empty_sources():
    with TestClient(app) as client:
        response = client.post("/ask", json={"question":"What is the weather in Dhaka today?"})
        assert response.status_code == 200
        assert "i don't know" in response.json()["answer"].lower()
        assert response.json()["sources"] == []

def test_source_detail_preserves_table_rows():
    with TestClient(app) as client:
        response = client.get("/source/table/Table%20A.1.1")
        assert response.status_code == 200
        data = response.json()
        assert data["columns"][3] == "Scales to big data"
        assert len(data["rows"]) == 8


def test_extra_request_fields_are_rejected():
    with TestClient(app) as client:
        response = client.post("/ask", json={"question": "Define supervised learning.", "debug": True})
        assert response.status_code == 422


def test_health_does_not_return_internal_index_error(monkeypatch):
    import app.main as main_module

    with TestClient(app) as client:
        monkeypatch.setattr(
            main_module,
            "index_error",
            "RuntimeError: /home/runner/private/reference-book.pdf",
        )
        response = client.get("/health")

    assert response.status_code == 200
    assert "/home/runner" not in response.text
    assert "initialization failed" in response.json()["error"].lower()


def test_startup_index_failure_returns_safe_not_ready_response(monkeypatch):
    import app.main as main_module

    class BrokenStore:
        chunks = []
        has_index = True

        @staticmethod
        def load():
            raise OSError("/private/path/reference.pdf is unavailable")

    monkeypatch.setattr(main_module, "store", BrokenStore())
    monkeypatch.setattr(main_module, "service", None)
    monkeypatch.setattr(main_module, "index_error", None)

    with TestClient(app) as client:
        health = client.get("/health")
        ask = client.post("/ask", json={"question": "Define supervised learning."})

    assert health.json()["status"] == "not_ready"
    assert health.json()["error"] == "Search index initialization failed."
    assert "/private/path" not in health.text
    assert ask.status_code == 503
