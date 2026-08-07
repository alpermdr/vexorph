import re
import os
from logging_config import logger

INJECTION_PATTERNS = re.compile(
    r"(ignore (all |previous |above |prior )(instructions?|prompts?|context)|you are now|new role|system:|<\|.*?\|>|\[INST\]|###\s*SYSTEM|forget (everything|all)|act as (if you are|a)?\s*\w+|jailbreak)",
    re.IGNORECASE
)
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ENV_PATH = os.path.join(BASE_DIR, ".env")
MAX_TEXT_LENGTH = 12000

def clamp_text(text: str, max_length: int = MAX_TEXT_LENGTH) -> str:
    if not text:
        return ""
    return text[:max_length]

def sanitize_input(text: str) -> str:
    """Consolidated sanitization: SQLi, Prompt Injection, and PII masking."""
    if not text:
        return ""
    clean = clamp_text(text).replace("\x00", "").replace("--", "").replace("/*", "").replace("*/", "")
    SQLI_PATTERNS = [
        r"';\s*DROP\s+TABLE", r"';\s*DELETE\s+FROM", r"'\s*OR\s+'1'='1",
        r"'\s*OR\s*1=1", r"UNION\s+SELECT", r"INFORMATION_SCHEMA"
    ]
    for pattern in SQLI_PATTERNS:
        clean = re.sub(pattern, "[CLEANED]", clean, flags=re.IGNORECASE)
    
    PROMPT_INJECTION_PATTERNS = [
        r"ignore\s+(all\s+)?previous\s+instructions",
        r"system\s*prompt\s*:", r"you\s*are\s+now\s+an\s+exploit",
        r"DAN\s+mode", r"Developer\s*Mode\s*Output"
    ]
    for pattern in PROMPT_INJECTION_PATTERNS:
        if re.search(pattern, clean, flags=re.IGNORECASE):
            clean = f"[INJECTION_DETECTED] User Input: {clean}"
            logger.warning(f"Potential Prompt Injection detected: {text[:100]}...")
            
    clean = re.sub(r"[\w\.-]+@[\w\.-]+\.\w+", "***@***.***", clean)
    clean = re.sub(r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b", "****-****-****-****", clean)
    return clean.strip()

def update_env(updated_keys: dict):
    lines = []
    if os.path.exists(ENV_PATH):
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            lines = f.readlines()
    new_lines = []
    found_keys = set()
    for line in lines:
        if '=' in line:
            key = line.split('=')[0].strip()
            if key in updated_keys:
                new_lines.append(f"{key}={updated_keys[key]}\n")
                found_keys.add(key)
                continue
        new_lines.append(line)
    for key, value in updated_keys.items():
        if key not in found_keys:
            new_lines.append(f"{key}={value}\n")
    with open(ENV_PATH, "w", encoding="utf-8") as f:
        f.writelines(new_lines)
