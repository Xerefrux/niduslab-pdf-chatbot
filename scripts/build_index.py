from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.retrieval import LocalVectorStore


def main() -> None:
    force_rebuild = "--force" in sys.argv
    store = LocalVectorStore()
    chunk_count = store.build(force=force_rebuild)
    feature_count = store.matrix.shape[1]

    print(f"Indexed {chunk_count} chunks.")
    print(f"Sparse vector features: {feature_count:,}.")
    print(f"Index manifest: {store.manifest_path}")


if __name__ == "__main__":
    main()
