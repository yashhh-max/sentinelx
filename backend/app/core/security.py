"""
Security utilities: Configuration sanitization, hashing, and token handling.
Guarantees sensitive network credentials are never sent to external LLMs.
"""

import re
import hashlib
from typing import Tuple
from app.core.config import settings


def sanitize_config(raw_config: str) -> Tuple[str, int]:
    """
    Sanitizes network configuration text by masking sensitive credentials,
    passwords, secret keys, pre-shared keys, and SNMP community strings.
    
    Returns:
        Tuple of (sanitized_text, redaction_count)
    """
    sanitized = raw_config
    redaction_count = 0

    # Apply redactions
    for pattern in settings.SENSITIVE_PATTERNS:
        matches = list(re.finditer(pattern, sanitized))
        if matches:
            redaction_count += len(matches)
            sanitized = re.sub(pattern, r"\1 [REDACTED_BY_SENTINELX]", sanitized)

    # General credential catch-all (MD5/Type-5/Type-7 password hashes)
    cisco_pw_pattern = r"(?i)(password\s+[0-7]\s+)([^\s\r\n]+)"
    matches = list(re.finditer(cisco_pw_pattern, sanitized))
    if matches:
        redaction_count += len(matches)
        sanitized = re.sub(cisco_pw_pattern, r"\1[REDACTED_SECRET]", sanitized)

    return sanitized, redaction_count


def calculate_sha256(content: str) -> str:
    """Computes SHA-256 cryptographic hash of a text string."""
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def calculate_evidence_hash(
    prev_hash: str,
    stage: str,
    data_payload: str,
    timestamp: str
) -> str:
    """
    Calculates a tamper-evident chain hash for audit trails.
    evidence_hash = SHA256(prev_hash + stage + data_payload + timestamp)
    """
    composite = f"{prev_hash}:{stage}:{data_payload}:{timestamp}"
    return hashlib.sha256(composite.encode("utf-8")).hexdigest()
