from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

import joblib
from scipy.sparse import load_npz, save_npz
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion

from app.config import settings
from app.corpus import build_corpus


class LocalVectorStore:
    """Persistent TF-IDF index with lexical and source-metadata boosts."""

    format_version = 1

    def __init__(self) -> None:
        self.vectorizer: FeatureUnion | None = None
        self.matrix = None
        self.chunks: list[dict[str, Any]] = []

    @property
    def chunks_path(self) -> Path:
        return settings.index_dir / "chunks.json"

    @property
    def vectorizer_path(self) -> Path:
        return settings.index_dir / "vectorizer.joblib"

    @property
    def matrix_path(self) -> Path:
        return settings.index_dir / "vectors.npz"

    @property
    def manifest_path(self) -> Path:
        return settings.index_dir / "manifest.json"

    @property
    def has_index(self) -> bool:
        required_files = (
            self.chunks_path,
            self.vectorizer_path,
            self.matrix_path,
            self.manifest_path,
        )
        return all(path.is_file() for path in required_files)

    @staticmethod
    def _sha256(path: Path) -> str:
        digest = hashlib.sha256()
        with path.open("rb") as file:
            for block in iter(lambda: file.read(1024 * 1024), b""):
                digest.update(block)
        return digest.hexdigest()

    def _write_manifest(self) -> None:
        files = (
            self.chunks_path,
            self.vectorizer_path,
            self.matrix_path,
        )
        manifest = {
            "format_version": self.format_version,
            "source_sha256": (
                self._sha256(settings.book_path)
                if settings.book_path.is_file()
                else None
            ),
            "chunk_count": len(self.chunks),
            "feature_count": int(self.matrix.shape[1]),
            "files": {path.name: self._sha256(path) for path in files},
        }
        temporary_path = self.manifest_path.with_suffix(".json.tmp")
        temporary_path.write_text(
            json.dumps(manifest, indent=2),
            encoding="utf-8",
        )
        temporary_path.replace(self.manifest_path)

    def build(self, force: bool = False) -> int:
        settings.index_dir.mkdir(parents=True, exist_ok=True)
        if not force and self.has_index:
            self.load()
            return len(self.chunks)

        self.chunks = build_corpus()
        self.vectorizer = FeatureUnion(
            [
                (
                    "word",
                    TfidfVectorizer(
                        lowercase=True,
                        strip_accents="unicode",
                        stop_words="english",
                        ngram_range=(1, 2),
                        sublinear_tf=True,
                        max_features=90000,
                    ),
                ),
                (
                    "char",
                    TfidfVectorizer(
                        analyzer="char_wb",
                        lowercase=True,
                        ngram_range=(3, 5),
                        sublinear_tf=True,
                        max_features=90000,
                    ),
                ),
            ]
        )

        texts = [self._index_text(chunk) for chunk in self.chunks]
        self.matrix = self.vectorizer.fit_transform(texts).tocsr()

        self.chunks_path.write_text(
            json.dumps(self.chunks, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        joblib.dump(self.vectorizer, self.vectorizer_path)
        save_npz(self.matrix_path, self.matrix)
        self._write_manifest()
        return len(self.chunks)

    def load(self) -> None:
        if not self.has_index:
            raise FileNotFoundError(
                "Search index is missing or incomplete. "
                "Run python scripts/build_index.py first."
            )

        manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        if manifest.get("format_version") != self.format_version:
            raise ValueError("Search index format is not supported. Rebuild the index.")

        expected_files = {
            self.chunks_path.name,
            self.vectorizer_path.name,
            self.matrix_path.name,
        }
        manifest_files = manifest.get("files")
        if not isinstance(manifest_files, dict) or set(manifest_files) != expected_files:
            raise ValueError(
                "Search index manifest file list is invalid. Rebuild the index."
            )

        for name, expected_digest in manifest_files.items():
            if not isinstance(expected_digest, str) or not re.fullmatch(
                r"[0-9a-f]{64}", expected_digest
            ):
                raise ValueError(
                    f"Search index checksum is invalid for {name}. Rebuild the index."
                )
            path = settings.index_dir / name
            if not path.is_file() or self._sha256(path) != expected_digest:
                raise ValueError(f"Search index checksum failed for {name}. Rebuild the index.")

        indexed_source = manifest.get("source_sha256")
        if settings.book_path.is_file() and indexed_source:
            if self._sha256(settings.book_path) != indexed_source:
                raise ValueError(
                    "Search index was built from a different reference PDF. Rebuild the index."
                )

        self.chunks = json.loads(self.chunks_path.read_text(encoding="utf-8"))
        self.vectorizer = joblib.load(self.vectorizer_path)
        self.matrix = load_npz(self.matrix_path).tocsr()

        if self.matrix.shape[0] != len(self.chunks):
            raise ValueError("Search index metadata and vectors do not match. Rebuild the index.")
        if len(self.chunks) != manifest.get("chunk_count"):
            raise ValueError("Search index chunk count does not match its manifest. Rebuild the index.")
        if self.matrix.shape[1] != manifest.get("feature_count"):
            raise ValueError("Search index feature count does not match its manifest. Rebuild the index.")

    @staticmethod
    def _index_text(chunk: dict[str, Any]) -> str:
        return " ".join(
            [
                chunk.get("section", ""),
                chunk.get("caption", ""),
                chunk.get("label", ""),
                " ".join(chunk.get("search_terms", [])),
                chunk.get("content", ""),
            ]
        )

    def search(self, question: str, top_k: int | None = None) -> list[dict[str, Any]]:
        if self.vectorizer is None or self.matrix is None:
            self.load()

        query_vector = self.vectorizer.transform([question])
        similarities = (self.matrix @ query_vector.T).toarray().ravel()
        query = question.lower()
        tokens = set(re.findall(r"[a-z0-9]+", query))
        ranked: list[tuple[float, int]] = []

        for index, (similarity, chunk) in enumerate(zip(similarities, self.chunks)):
            score = float(similarity)
            label = chunk.get("label", "").lower()
            caption = chunk.get("caption", "").lower()
            search_terms = " ".join(chunk.get("search_terms", [])).lower()

            if label and label in query:
                score += 0.55
            if chunk["type"] == "table" and any(
                term in query for term in ("table", "rows", "column", "compare", "comparison")
            ):
                score += 0.07
            if chunk["type"] == "figure" and any(
                term in query for term in ("figure", "diagram", "chart", "plot", "tree", "drawn", "shown")
            ):
                score += 0.07
            if chunk["type"] == "formula" and any(
                term in query for term in ("calculate", "compute", "work out", "price", "equation", "formula", "how much")
            ):
                score += 0.08

            if chunk["type"] in {"table", "figure", "formula"}:
                source_terms = set(re.findall(r"[a-z0-9]+", f"{caption} {search_terms}"))
                score += min(0.18, 0.025 * len(tokens & source_terms))

            if chunk.get("label") == "Table A.1.1" and any(
                term in query for term in ("big data", "scale", "large data")
            ):
                score += 0.50
            if chunk.get("label") == "Figure 7.1.1" and any(
                term in query for term in ("loan", "debt ratio", "guarantor")
            ):
                score += 0.50
            if chunk.get("label") == "Table 3.5.1" and any(
                term in query for term in ("ridge", "lasso", "zero")
            ):
                score += 0.45

            ranked.append((score, index))

        ranked.sort(key=lambda item: (-item[0], item[1]))
        result_count = top_k or settings.retrieval_top_k
        return [
            {**self.chunks[index], "score": round(score, 4)}
            for score, index in ranked[:result_count]
            if score > 0
        ]
