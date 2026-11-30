"""Policy-section retrieval only; no eval data, generation or OpenRouter access."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MODEL_ID = 'minishlab/potion-base-8M'
RRF_K = 60


@dataclass(frozen=True)
class Chunk:
    source_id: str
    text: str
    country: str | None
    file: str
    section: int


def load_chunks(root: Path = ROOT) -> list[Chunk]:
    """One unchanged catalog section per chunk; validate against its policy file."""
    catalog = json.loads((root / 'data/policies/source_catalog.json').read_text())
    chunks = []
    for source_id, row in sorted(catalog.items()):
        path = (root / row['file']).resolve()
        if not path.is_relative_to((root / 'data/policies').resolve()) or path.suffix != '.md':
            raise ValueError('Only policy Markdown may enter the index')
        sections = re.split(r'^## ', path.read_text(), flags=re.MULTILINE)[1:]
        section = sections[row['section'] - 1]
        if f'Source ID: {source_id}\n' not in section or row['text'] not in section:
            raise ValueError(f'Catalog/policy mismatch: {source_id}')
        if row['country'] not in (None, 'UA', 'PL', 'DE'):
            raise ValueError('Invalid catalog country')
        chunks.append(Chunk(source_id, row['text'], row['country'], row['file'], row['section']))
    return chunks


def tokens(text: str) -> list[str]:
    return re.findall(r'[a-z0-9]+', text.lower())


class Retriever:
    def __init__(self, chunks: list[Chunk], encoder: Any = None) -> None:
        from rank_bm25 import BM25Okapi
        if not chunks or len({c.source_id for c in chunks}) != len(chunks):
            raise ValueError('Corpus must contain unique nonempty sections')
        self.chunks = chunks
        self.bm25 = BM25Okapi([tokens(c.text) for c in chunks], k1=1.5, b=0.75)
        self.encoder = encoder
        self.vectors = None
        if encoder is not None:
            self.vectors = self._encode([c.text for c in chunks])

    def _encode(self, texts: list[str]) -> Any:
        import numpy as np
        vectors = np.asarray(self.encoder.encode(texts), dtype=float)
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        if not np.isfinite(vectors).all() or (norms == 0).any():
            raise ValueError('Invalid embedding vectors')
        return vectors / norms

    def search(self, question: str, country: str | None, *, method: str = 'hybrid',
               k: int = 3, candidate_source_ids: list[str] | None = None) -> list[dict[str, Any]]:
        """None country admits common policies only; candidates restrict provided_only."""
        if country not in (None, 'UA', 'PL', 'DE'):
            raise ValueError('Unsupported employment country')
        if method not in ('bm25', 'hybrid') or k < 1:
            raise ValueError('Invalid retrieval configuration')
        allowed = set(candidate_source_ids) if candidate_source_ids is not None else None
        known = {c.source_id for c in self.chunks}
        if allowed is not None and not allowed <= known:
            raise ValueError('Unknown candidate source ID')
        indices = [i for i, c in enumerate(self.chunks)
                   if c.country in (None, country) and (allowed is None or c.source_id in allowed)]
        lexical = self.bm25.get_scores(tokens(question))
        bm_order = sorted(indices, key=lambda i: (-float(lexical[i]), self.chunks[i].source_id))
        bm_ranks = {i: rank for rank, i in enumerate(bm_order, 1)}
        dense_scores: dict[int, float] = {}
        dense_ranks: dict[int, int] = {}
        if method == 'hybrid':
            if self.encoder is None:
                raise RuntimeError('Hybrid requires real local embeddings; no fallback')
            query = self._encode([question])[0]
            dense_scores = {i: float(self.vectors[i] @ query) for i in indices}
            order = sorted(indices, key=lambda i: (-dense_scores[i], self.chunks[i].source_id))
            dense_ranks = {i: rank for rank, i in enumerate(order, 1)}
        scores = {i: (1 / (RRF_K + bm_ranks[i]) + 1 / (RRF_K + dense_ranks[i])
                      if method == 'hybrid' else float(lexical[i])) for i in indices}
        ranked = sorted(indices, key=lambda i: (-scores[i], self.chunks[i].source_id))
        return [{**asdict(self.chunks[i]), 'score': scores[i], 'bm25_score': float(lexical[i]),
                 'dense_score': dense_scores.get(i), 'bm25_rank': bm_ranks[i],
                 'dense_rank': dense_ranks.get(i)} for i in ranked[:k]]
