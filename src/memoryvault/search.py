#!/usr/bin/env python3
"""
Memory search engine with TF-IDF similarity matching.

Provides zero-dependency semantic-like search using TF-IDF vectorization
and cosine similarity.
"""

import math
import re
import time
from collections import Counter, defaultdict
from typing import List, Dict, Tuple, Optional, Set
from .models import Memory


class TFIDFSearch:
    """TF-IDF based memory search engine."""

    def __init__(self):
        self._vocabulary: Dict[str, int] = {}
        self._idf: Dict[str, float] = {}
        self._doc_count: int = 0
        self._dirty: bool = True

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        """Tokenize text into lowercase words."""
        text = text.lower()
        # Split on non-alphanumeric characters
        tokens = re.findall(r'[a-z0-9\u4e00-\u9fff]+', text)
        return tokens

    @staticmethod
    def _tokenize_chinese(text: str) -> List[str]:
        """Simple Chinese character bigram tokenization."""
        tokens = []
        text = text.lower()
        # Extract Chinese character sequences
        chinese_chars = re.findall(r'[\u4e00-\u9fff]+', text)
        for seq in chinese_chars:
            if len(seq) == 1:
                tokens.append(seq)
            else:
                for i in range(len(seq) - 1):
                    tokens.append(seq[i:i+2])
                # Also add individual characters for short matches
                for ch in seq:
                    tokens.append(ch)
        # Also add non-Chinese tokens
        non_chinese = re.findall(r'[a-z0-9]+', text)
        tokens.extend(non_chinese)
        return tokens

    def _build_index(self, memories: List[Memory]):
        """Build TF-IDF index from memories."""
        self._vocabulary = {}
        self._idf = {}
        self._doc_count = len(memories)

        if self._doc_count == 0:
            self._dirty = False
            return

        # Count document frequency for each term
        df: Counter = Counter()
        for mem in memories:
            tokens = set(self._tokenize_chinese(mem.content))
            for tag in mem.tags:
                tokens.update(self._tokenize_chinese(tag))
            for token in tokens:
                df[token] += 1

        # Calculate IDF
        for term, freq in df.items():
            self._idf[term] = math.log((self._doc_count + 1) / (freq + 1)) + 1
            self._vocabulary[term] = len(self._vocabulary)

        self._dirty = False

    def _tfidf_vector(self, text: str) -> Dict[str, float]:
        """Calculate TF-IDF vector for a text."""
        tokens = self._tokenize_chinese(text)
        if not tokens:
            return {}

        tf = Counter(tokens)
        total = len(tokens)
        vector = {}

        for term, count in tf.items():
            tf_val = count / total
            idf_val = self._idf.get(term, math.log(self._doc_count + 2))
            vector[term] = tf_val * idf_val

        return vector

    @staticmethod
    def _cosine_similarity(v1: Dict[str, float], v2: Dict[str, float]) -> float:
        """Calculate cosine similarity between two vectors."""
        if not v1 or not v2:
            return 0.0

        common_keys = set(v1.keys()) & set(v2.keys())
        if not common_keys:
            return 0.0

        dot = sum(v1[k] * v2[k] for k in common_keys)
        norm1 = math.sqrt(sum(v ** 2 for v in v1.values()))
        norm2 = math.sqrt(sum(v ** 2 for v in v2.values()))

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot / (norm1 * norm2)

    def search(self, query: str, memories: List[Memory],
               limit: int = 10, threshold: float = 0.0) -> List[Tuple[Memory, float]]:
        """Search memories by query with TF-IDF similarity scoring."""
        if not memories or not query.strip():
            return []

        # Rebuild index if needed
        if self._dirty:
            self._build_index(memories)

        query_vector = self._tfidf_vector(query)
        if not query_vector:
            return []

        results = []
        for mem in memories:
            # Combine content and tags for matching
            combined = f"{mem.content} {' '.join(mem.tags)}"
            mem_vector = self._tfidf_vector(combined)

            sim = self._cosine_similarity(query_vector, mem_vector)

            # Boost by importance and recency
            recency = max(0.0, 1.0 - (time.time() - mem.last_accessed) / 86400)
            boosted = sim * 0.6 + mem.importance * 0.25 + recency * 0.15

            if boosted >= threshold:
                results.append((mem, boosted))

        results.sort(key=lambda x: x[1], reverse=True)
        return results[:limit]

    def find_similar(self, memory: Memory, all_memories: List[Memory],
                     limit: int = 5) -> List[Tuple[Memory, float]]:
        """Find memories similar to a given memory."""
        if self._dirty:
            self._build_index(all_memories)

        query_vector = self._tfidf_vector(memory.content)
        if not query_vector:
            return []

        results = []
        for mem in all_memories:
            if mem.memory_id == memory.memory_id:
                continue
            mem_vector = self._tfidf_vector(mem.content)
            sim = self._cosine_similarity(query_vector, mem_vector)
            if sim > 0.1:
                results.append((mem, sim))

        results.sort(key=lambda x: x[1], reverse=True)
        return results[:limit]

    def mark_dirty(self):
        """Mark index as needing rebuild."""
        self._dirty = True


class FuzzyMatcher:
    """Simple fuzzy string matching for tag and ID lookup."""

    @staticmethod
    def ratio(s1: str, s2: str) -> float:
        """Calculate similarity ratio between two strings (0-1)."""
        if not s1 or not s2:
            return 0.0
        s1, s2 = s1.lower(), s2.lower()

        # Quick exact match
        if s1 == s2:
            return 1.0

        # Contains match
        if s1 in s2 or s2 in s1:
            return 0.9

        # Levenshtein-based similarity
        len1, len2 = len(s1), len(s2)
        if len1 == 0 or len2 == 0:
            return 0.0

        # Use SequenceMatcher-like approach
        shorter, longer = (s1, s2) if len1 <= len2 else (s2, s1)
        len_s, len_l = len(shorter), len(longer)

        matches = 0
        for i in range(len_s):
            if shorter[i] in longer:
                matches += 1

        return (2.0 * matches) / (len1 + len2)

    @staticmethod
    def find_best_match(query: str, candidates: List[str],
                        threshold: float = 0.5) -> Optional[str]:
        """Find the best matching candidate for a query."""
        if not candidates:
            return None

        best_score = 0.0
        best_match = None

        for candidate in candidates:
            score = FuzzyMatcher.ratio(query, candidate)
            if score > best_score:
                best_score = score
                best_match = candidate

        return best_match if best_score >= threshold else None
