from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")


def _book_path() -> Path:
    configured = Path(
        os.getenv(
            "BOOK_PATH",
            "data/reference/Machine_Learning_Essentials.pdf",
        )
    ).expanduser()
    return configured if configured.is_absolute() else ROOT_DIR / configured


@dataclass(frozen=True)
class Settings:
    book_path: Path = _book_path()
    index_dir: Path = ROOT_DIR / "data/index"
    curated_dir: Path = ROOT_DIR / "data/curated"
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "").strip()
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip()
    gemini_timeout_seconds: float = float(os.getenv("GEMINI_TIMEOUT_SECONDS", "45"))
    retrieval_top_k: int = int(os.getenv("RETRIEVAL_TOP_K", "7"))
    min_relevance_score: float = float(os.getenv("MIN_RELEVANCE_SCORE", "0.065"))
    max_question_chars: int = int(os.getenv("MAX_QUESTION_CHARS", "1200"))

    def __post_init__(self) -> None:
        if self.gemini_timeout_seconds <= 0:
            raise ValueError("GEMINI_TIMEOUT_SECONDS must be greater than zero.")
        if self.retrieval_top_k < 1:
            raise ValueError("RETRIEVAL_TOP_K must be at least 1.")
        if self.max_question_chars < 1:
            raise ValueError("MAX_QUESTION_CHARS must be at least 1.")
        if not 0 <= self.min_relevance_score <= 1:
            raise ValueError("MIN_RELEVANCE_SCORE must be between 0 and 1.")


settings = Settings()
