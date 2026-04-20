"""
token_manager.py
────────────────
Custom tokenizer + per-user token budget tracking via SQLite.

Each user key gets:
  - tokens_used   : cumulative tokens consumed
  - tokens_limit  : maximum allowance (default 500 000)
  - last_reset    : ISO timestamp of last manual reset

Tokenization strategy (no external service needed):
  1. Try tiktoken cl100k_base (accurate for GPT-4 / Claude rough approx)
  2. Fallback: word-count × 1.3  (good enough when tiktoken unavailable)
"""

import re
import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional
from logging_config import logger

# ── Constants ─────────────────────────────────────────────────────────────────

DEFAULT_TOKEN_LIMIT = 500_000          # tokens per key
DB_PATH             = "users.sqlite3"  # shared with auth tables

# ── Tokenizer ─────────────────────────────────────────────────────────────────

try:
    import tiktoken
    _enc = tiktoken.get_encoding("cl100k_base")
    _USE_TIKTOKEN = True
    logger.info("✅ tiktoken loaded — using cl100k_base encoder")
except Exception:
    _enc = None
    _USE_TIKTOKEN = False
    logger.warning("⚠️  tiktoken unavailable — using word-count approximation")


def count_tokens(text: str) -> int:
    """Count tokens in a single text string."""
    if not text:
        return 0
    if _USE_TIKTOKEN and _enc:
        try:
            return len(_enc.encode(text))
        except Exception:
            pass
    # Fallback: split on whitespace + punctuation, multiply by 1.3
    words = len(re.findall(r"\S+", text))
    return max(1, int(words * 1.3))


def count_messages_tokens(messages: List[Dict[str, Any]]) -> int:
    """Count tokens across a list of {role, content} message dicts."""
    total = 0
    for msg in messages:
        content = msg.get("content", "")
        if isinstance(content, str):
            total += count_tokens(content)
        elif isinstance(content, list):
            for part in content:
                if isinstance(part, dict) and part.get("type") == "text":
                    total += count_tokens(part.get("text", ""))
        # Add a small overhead per message (role tag etc.)
        total += 4
    return total


# ── Database helpers ───────────────────────────────────────────────────────────

def _get_conn() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH)


def init_token_table() -> None:
    """Create token_usage table if it does not exist."""
    conn = _get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS token_usage (
            username     TEXT PRIMARY KEY,
            tokens_used  INTEGER NOT NULL DEFAULT 0,
            tokens_limit INTEGER NOT NULL DEFAULT 500000,
            last_reset   TEXT    NOT NULL DEFAULT (datetime('now'))
        )
    """)
    conn.commit()
    conn.close()


def _ensure_user(conn: sqlite3.Connection, username: str) -> None:
    conn.execute(
        """INSERT OR IGNORE INTO token_usage (username, tokens_used, tokens_limit, last_reset)
           VALUES (?, 0, ?, datetime('now'))""",
        (username, DEFAULT_TOKEN_LIMIT),
    )


# ── Public API ─────────────────────────────────────────────────────────────────

def get_usage(username: str) -> Dict[str, Any]:
    """Return current token usage info for *username*."""
    conn = _get_conn()
    _ensure_user(conn, username)
    conn.commit()
    row = conn.execute(
        "SELECT tokens_used, tokens_limit, last_reset FROM token_usage WHERE username = ?",
        (username,),
    ).fetchone()
    conn.close()

    used, limit, reset = row
    return {
        "username":         username,
        "tokens_used":      used,
        "tokens_limit":     limit,
        "tokens_remaining": max(0, limit - used),
        "percent_used":     round(used / limit * 100, 2) if limit > 0 else 100.0,
        "last_reset":       reset,
    }


def check_limit(username: str, estimated_tokens: int = 0) -> tuple:
    """
    Check whether *username* has enough budget for *estimated_tokens*.
    Returns (allowed: bool, usage_info: dict).
    """
    info = get_usage(username)
    allowed = info["tokens_remaining"] >= estimated_tokens
    return allowed, info


# ── Credit Multipliers ───────────────────────────────────────────────────────

CREDIT_MULTIPLIERS = {
    # Economic Models (1 Token = 1 Credit)
    "gemini-2.0-flash": 1.0,
    "llama-3.1-8b": 1.0,
    "mistral-nemo": 1.0,
    "gpt-4o-mini": 1.0,
    
    # Premium Models (1 Token = 15 Credits)
    "gpt-4o": 15.0,
    "claude-3-5-sonnet-20240620": 15.0,
    "gemini-1.5-pro": 15.0,
    
    # Default fallback
    "default": 1.0
}

def add_usage(username: str, tokens: int, model_id: str = "default") -> Dict[str, Any]:
    """
    Add credits to *username*'s running total based on the model's multiplier.
    Returns updated usage.
    """
    multiplier = CREDIT_MULTIPLIERS.get(model_id, CREDIT_MULTIPLIERS["default"])
    billed_credits = int(tokens * multiplier)
    
    conn = _get_conn()
    _ensure_user(conn, username)
    conn.execute(
        "UPDATE token_usage SET tokens_used = tokens_used + ? WHERE username = ?",
        (billed_credits, username),
    )
    conn.commit()
    conn.close()
    
    logger.info(f"📊 {billed_credits} credits billed to '{username}' ({tokens} tokens x {multiplier}x multiplier for {model_id})")
        
    return get_usage(username)


def set_limit(username: str, limit: int) -> Dict[str, Any]:
    """Set the token limit for *username*."""
    conn = _get_conn()
    _ensure_user(conn, username)
    conn.execute(
        "UPDATE token_usage SET tokens_limit = ? WHERE username = ?",
        (limit, username),
    )
    conn.commit()
    conn.close()
    logger.info(f"Token limit for '{username}' set to {limit:,}")
    return get_usage(username)


def reset_usage(username: str) -> Dict[str, Any]:
    """Reset *username*'s consumed tokens to 0."""
    conn = _get_conn()
    _ensure_user(conn, username)
    conn.execute(
        "UPDATE token_usage SET tokens_used = 0, last_reset = datetime('now') WHERE username = ?",
        (username,),
    )
    conn.commit()
    conn.close()
    logger.info(f"Token usage reset for '{username}'")
    return get_usage(username)


def list_all_usage() -> List[Dict[str, Any]]:
    """Return usage info for every registered user (admin use)."""
    conn = _get_conn()
    rows = conn.execute(
        "SELECT username, tokens_used, tokens_limit, last_reset FROM token_usage ORDER BY tokens_used DESC"
    ).fetchall()
    conn.close()
    result = []
    for username, used, limit, reset in rows:
        result.append({
            "username":         username,
            "tokens_used":      used,
            "tokens_limit":     limit,
            "tokens_remaining": max(0, limit - used),
            "percent_used":     round(used / limit * 100, 2) if limit > 0 else 100.0,
            "last_reset":       reset,
        })
    return result
