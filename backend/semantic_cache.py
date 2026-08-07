"""
Hybrid Semantic Cache — Redis BM25 + In-Memory BM25 Fallback
=============================================================
Primary  : Redis HASH storage + rank_bm25 scoring at query time
Fallback : In-memory OrderedDict + rank_bm25 (if Redis is unavailable)

No embedding models, no LLM calls — pure algorithmic relevance.
"""

import hashlib
import json
import time
import logging
import os
from typing import List, Optional, Tuple, Dict, Any, Set
from collections import OrderedDict

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────
#  Tokenizer (shared by all cache classes)
# ──────────────────────────────────────────────────────────────

_STOPWORDS: Set[str] = {
    "a", "an", "the", "is", "it", "in", "of", "to", "and", "or",
    "for", "on", "at", "by", "with", "this", "that", "be", "are",
    "was", "were", "have", "has", "had", "do", "does", "did",
    "bir", "bu", "şu", "ve", "veya", "ile", "için", "de", "da",
    "ne", "ki", "mi", "mı", "mu", "mü", "ben", "sen", "o",
}

def _tokenize(text: str) -> List[str]:
    """Lowercase, strip punctuation, remove stopwords."""
    text = (text or "").lower().strip()
    tokens = []
    word = []
    for ch in text:
        if ch.isalnum() or ch in ("'", "\u2019"):
            word.append(ch)
        else:
            if word:
                t = "".join(word)
                if t not in _STOPWORDS:
                    tokens.append(t)
                word = []
    if word:
        t = "".join(word)
        if t not in _STOPWORDS:
            tokens.append(t)
    return tokens


def _make_key(text: str, tags: Optional[List[str]]) -> str:
    base = " ".join(_tokenize(text))
    tag_part = ",".join(sorted(tags or []))
    raw = f"{base}|{tag_part}"
    return hashlib.sha256(raw.encode()).hexdigest()


def _normalize_bm25_score(raw_score: float, k: float = 1.0) -> float:
    """Normalize BM25 score to 0-1 range using: score / (score + k).

    With k=1.0 the mapping is approximately:
        BM25  5.0  → 0.833
        BM25  6.0  → 0.857
        BM25  6.14 → 0.860  (the 0.86 threshold)
        BM25 10.0  → 0.909
    """
    if raw_score <= 0:
        return 0.0
    return raw_score / (raw_score + k)


# ──────────────────────────────────────────────────────────────
#  In-Memory BM25 Cache (Fallback)
# ──────────────────────────────────────────────────────────────

class InMemoryBM25Cache:
    """Pure in-memory BM25 cache — no external dependencies beyond rank_bm25."""

    def __init__(self, max_size: int = 200, threshold: float = 5.0):
        self.max_size = max_size
        self.threshold = threshold
        self._store: OrderedDict[str, Dict[str, Any]] = OrderedDict()

    def _bm25_scores(self, query_tokens: List[str]) -> List[Tuple[str, float]]:
        try:
            from rank_bm25 import BM25Okapi
        except ImportError:
            return []

        items = list(self._store.values())
        if not items:
            return []

        corpus = [item["tokens"] for item in items]
        keys   = [item["key"]    for item in items]

        if not any(corpus):
            return []

        bm25 = BM25Okapi(corpus)
        scores = bm25.get_scores(query_tokens)
        return list(zip(keys, scores))

    def query(self, text: str, tags: Optional[List[str]] = None) -> Tuple[Optional[str], float]:
        query_tokens = _tokenize(text)
        if not query_tokens:
            return None, 0.0

        tag_set = set(tags or [])
        scored = self._bm25_scores(query_tokens)
        if not scored:
            return None, 0.0

        best_key, best_raw = max(scored, key=lambda x: x[1])
        best_score = _normalize_bm25_score(best_raw)

        if best_score < self.threshold:
            return None, best_score

        item = self._store.get(best_key)
        if not item:
            return None, 0.0

        if tag_set and not (set(item.get("tags", [])) & tag_set):
            return None, 0.0

        self._store.move_to_end(best_key)
        return item["value"], best_score

    def add(self, text: str, value: str, tags: Optional[List[str]] = None) -> str:
        key = _make_key(text, tags)
        self._store[key] = {
            "key":    key,
            "text":   text,
            "tokens": _tokenize(text),
            "value":  value,
            "tags":   list(tags or []),
            "ts":     time.time(),
        }
        self._store.move_to_end(key)
        while len(self._store) > self.max_size:
            self._store.popitem(last=False)
        return key

    def clear(self):
        self._store.clear()

    @property
    def size(self) -> int:
        return len(self._store)


# ──────────────────────────────────────────────────────────────
#  Redis BM25 Cache (Primary)
# ──────────────────────────────────────────────────────────────

class RedisBM25Cache:
    """
    Stores cache entries as Redis HASHes.
    BM25 scoring is done in-process after fetching all entries from Redis.

    Key layout:
        sc:entry:{sha256}   → HASH  {text, tokens_json, value, tags_json, ts}
        sc:index            → SET   (all entry keys, for scanning)
    """

    PREFIX  = "sc:entry:"
    IDX_KEY = "sc:index"

    def __init__(self, redis_url: str, max_size: int = 500,
                 threshold: float = 5.0, ttl: int = 86400):
        self._url      = redis_url
        self.max_size  = max_size
        self.threshold = threshold
        self.ttl       = ttl
        self._r        = None   # lazy connect

    def _connect(self):
        if self._r is not None:
            return True
        try:
            import redis as redislib
            client = redislib.from_url(self._url, decode_responses=True,
                                       socket_connect_timeout=2,
                                       socket_timeout=2)
            client.ping()
            self._r = client
            logger.info(f"✅ Redis connected: {self._url}")
            return True
        except Exception as e:
            logger.warning(f"⚠️  Redis unavailable — fallback active. ({e})")
            return False

    def is_available(self) -> bool:
        return self._connect()

    def _all_entries(self) -> List[Dict[str, Any]]:
        keys = self._r.smembers(self.IDX_KEY)
        entries = []
        dead = []
        for k in keys:
            raw = self._r.hgetall(k)
            if not raw:
                dead.append(k)
                continue
            try:
                entries.append({
                    "redis_key": k,
                    "key":       k[len(self.PREFIX):],
                    "text":      raw.get("text", ""),
                    "tokens":    json.loads(raw.get("tokens_json", "[]")),
                    "value":     raw.get("value", ""),
                    "tags":      json.loads(raw.get("tags_json", "[]")),
                    "ts":        float(raw.get("ts", 0)),
                })
            except Exception:
                dead.append(k)
        if dead:
            self._r.srem(self.IDX_KEY, *dead)
        return entries

    def _bm25_scores(self, query_tokens: List[str],
                     entries: List[Dict]) -> List[Tuple[Dict, float]]:
        try:
            from rank_bm25 import BM25Okapi
        except ImportError:
            return []

        corpus = [e["tokens"] for e in entries]
        if not any(corpus):
            return []

        bm25 = BM25Okapi(corpus)
        scores = bm25.get_scores(query_tokens)
        return list(zip(entries, scores))

    def query(self, text: str, tags: Optional[List[str]] = None) -> Tuple[Optional[str], float]:
        if not self._connect():
            return None, 0.0

        query_tokens = _tokenize(text)
        if not query_tokens:
            return None, 0.0

        try:
            entries = self._all_entries()
            if not entries:
                return None, 0.0

            tag_set = set(tags or [])
            if tag_set:
                entries = [e for e in entries if set(e["tags"]) & tag_set]
            if not entries:
                return None, 0.0

            scored = self._bm25_scores(query_tokens, entries)
            if not scored:
                return None, 0.0

            best_entry, best_raw = max(scored, key=lambda x: x[1])
            best_score = _normalize_bm25_score(best_raw)

            if best_score < self.threshold:
                return None, best_score

            # Refresh TTL on hit
            self._r.expire(best_entry["redis_key"], self.ttl)
            return best_entry["value"], best_score

        except Exception as e:
            logger.error(f"Redis query error: {e}")
            return None, 0.0

    def add(self, text: str, value: str, tags: Optional[List[str]] = None) -> str:
        if not self._connect():
            return ""

        key     = _make_key(text, tags)
        rkey    = self.PREFIX + key
        payload = {
            "text":       text,
            "tokens_json": json.dumps(_tokenize(text)),
            "value":      value,
            "tags_json":  json.dumps(list(tags or [])),
            "ts":         str(time.time()),
        }

        try:
            pipe = self._r.pipeline()
            pipe.hset(rkey, mapping=payload)
            pipe.expire(rkey, self.ttl)
            pipe.sadd(self.IDX_KEY, rkey)
            pipe.execute()

            # Evict if over max_size (remove oldest by ts)
            all_keys = self._r.smembers(self.IDX_KEY)
            if len(all_keys) > self.max_size:
                entries = self._all_entries()
                entries.sort(key=lambda e: e["ts"])
                to_remove = entries[: len(entries) - self.max_size]
                for old in to_remove:
                    pipe = self._r.pipeline()
                    pipe.delete(old["redis_key"])
                    pipe.srem(self.IDX_KEY, old["redis_key"])
                    pipe.execute()

        except Exception as e:
            logger.error(f"Redis add error: {e}")

        return key

    def clear(self):
        if not self._connect():
            return
        try:
            keys = self._r.smembers(self.IDX_KEY)
            if keys:
                self._r.delete(*keys)
            self._r.delete(self.IDX_KEY)
        except Exception as e:
            logger.error(f"Redis clear error: {e}")

    @property
    def size(self) -> int:
        if not self._connect():
            return 0
        try:
            return self._r.scard(self.IDX_KEY)
        except Exception:
            return 0


# ──────────────────────────────────────────────────────────────
#  Hybrid Router
# ──────────────────────────────────────────────────────────────

class SemanticCache:
    """
    Hybrid SemanticCache:
      - Tries Redis BM25 first.
      - On any Redis failure, automatically falls back to in-memory BM25.
      - API is fully synchronous (no async required by callers).
    """

    def __init__(self,
                 redis_url: str = "redis://localhost:6379",
                 redis_enabled: bool = True,
                 max_size: int = 500,
                 threshold: float = 5.0,
                 ttl: int = 86400):

        self._fallback = InMemoryBM25Cache(max_size=max_size, threshold=threshold)

        if redis_enabled:
            self._redis = RedisBM25Cache(
                redis_url=redis_url,
                max_size=max_size,
                threshold=threshold,
                ttl=ttl,
            )
        else:
            self._redis = None

    def _use_redis(self) -> bool:
        return self._redis is not None and self._redis.is_available()

    def query(self, text: str, tags: Optional[List[str]] = None) -> Tuple[Optional[str], float]:
        if self._use_redis():
            return self._redis.query(text, tags)
        return self._fallback.query(text, tags)

    def add(self, text: str, value: str, tags: Optional[List[str]] = None) -> str:
        if self._use_redis():
            return self._redis.add(text, value, tags)
        return self._fallback.add(text, value, tags)

    def clear(self):
        if self._use_redis():
            self._redis.clear()
        self._fallback.clear()

    @property
    def size(self) -> int:
        if self._use_redis():
            return self._redis.size
        return self._fallback.size

    @property
    def backend(self) -> str:
        return "redis" if self._use_redis() else "in-memory"


# ──────────────────────────────────────────────────────────────
#  Environment helpers
# ──────────────────────────────────────────────────────────────

def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, str(default)))
    except ValueError:
        return default


def _env_bool(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).lower() == "true"


# ──────────────────────────────────────────────────────────────
#  Global singleton
# ──────────────────────────────────────────────────────────────

semantic_cache = SemanticCache(
    redis_url    = os.getenv("REDIS_URL", "redis://localhost:6379"),
    redis_enabled= _env_bool("REDIS_ENABLED", True),
    max_size     = _env_int("SEMANTIC_CACHE_MAX_SIZE", 500),
    threshold    = _env_float("SEMANTIC_CACHE_THRESHOLD", 0.86),
    ttl          = _env_int("SEMANTIC_CACHE_TTL", 86400),
)
