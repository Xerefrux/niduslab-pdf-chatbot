from app.retrieval import LocalVectorStore

def test_retrieval_finds_scale_table():
    store = LocalVectorStore(); store.load()
    results = store.search("Which algorithms are slow to scale to big data?")
    assert results[0]["label"] == "Table A.1.1"

def test_retrieval_finds_loan_figure():
    store = LocalVectorStore(); store.load()
    results = store.search("Loan tree income above 40k, debt ratio 0.5")
    assert results[0]["label"] == "Figure 7.1.1"

def test_retrieval_keeps_table_rows_structured():
    store = LocalVectorStore(); store.load()
    table = next(x for x in store.chunks if x.get("label") == "Table 3.5.1")
    assert "Property: Sets weights exactly to zero | Ordinary least squares: no | Ridge: no | Lasso: yes" in table["content"]


def test_corrupted_index_artifact_fails_closed(tmp_path, monkeypatch):
    from dataclasses import replace

    import pytest

    from app.config import settings
    import app.retrieval as retrieval_module

    monkeypatch.setattr(
        retrieval_module,
        "settings",
        replace(settings, index_dir=tmp_path),
    )
    store = LocalVectorStore()
    store.build(force=True)
    store.chunks_path.write_text("{}", encoding="utf-8")

    with pytest.raises(ValueError, match="checksum"):
        LocalVectorStore().load()


def test_index_rejects_a_different_reference_pdf(tmp_path, monkeypatch):
    from dataclasses import replace

    import pytest

    from app.config import settings
    import app.retrieval as retrieval_module

    test_settings = replace(settings, index_dir=tmp_path)
    monkeypatch.setattr(retrieval_module, "settings", test_settings)
    store = LocalVectorStore()
    store.build(force=True)

    changed_pdf = tmp_path / "different-reference.pdf"
    changed_pdf.write_bytes(settings.book_path.read_bytes() + b"changed")
    monkeypatch.setattr(
        retrieval_module,
        "settings",
        replace(test_settings, book_path=changed_pdf),
    )

    with pytest.raises(ValueError, match="different reference PDF"):
        LocalVectorStore().load()


def test_index_manifest_rejects_unexpected_file_paths(tmp_path, monkeypatch):
    import json
    from dataclasses import replace

    import pytest

    from app.config import settings
    import app.retrieval as retrieval_module

    monkeypatch.setattr(
        retrieval_module,
        "settings",
        replace(settings, index_dir=tmp_path),
    )
    store = LocalVectorStore()
    store.build(force=True)
    manifest = json.loads(store.manifest_path.read_text(encoding="utf-8"))
    manifest["files"]["../../.env"] = "0" * 64
    store.manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    with pytest.raises(ValueError, match="manifest file list"):
        LocalVectorStore().load()
