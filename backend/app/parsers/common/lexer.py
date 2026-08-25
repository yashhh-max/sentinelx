"""
Lexical Normalization and Tokenization Engine for Multi-Vendor Network CLI.
Normalizes whitespace, line endings, comments, and verified command abbreviations while preserving raw lines.
"""

import re
from typing import List
from pydantic import BaseModel


class LexicalToken(BaseModel):
    """Normalized line token with original line reference and indentation metadata."""
    line_number: int
    raw_line: str
    normalized_line: str
    indent_level: int
    is_comment: bool
    is_empty: bool


class Lexer:
    """Multi-vendor CLI Lexer."""

    SAFE_ABBREVIATIONS = [
        (r"^ip\s+ssh\s+ver\s+", "ip ssh version "),
        (r"^\s*trans(?:port)?\s+in(?:p|put)?\s+", "transport input "),
        (r"^\s*exec-to\s+", "exec-timeout "),
        (r"^\s*serv(?:ice)?\s+pass(?:word-encryption)?", "service password-encryption"),
        (r"^\s*logg(?:ing)?\s+srv\s+", "logging server "),
        (r"^\s*proto(?:col)?-ver(?:sion)?\s+", "protocol-version "),
    ]

    def tokenize(self, content: str) -> List[LexicalToken]:
        tokens: List[LexicalToken] = []
        lines = content.splitlines()

        for idx, raw in enumerate(lines):
            line_num = idx + 1
            stripped = raw.strip()

            if not stripped:
                tokens.append(LexicalToken(
                    line_number=line_num,
                    raw_line=raw,
                    normalized_line="",
                    indent_level=0,
                    is_comment=False,
                    is_empty=True
                ))
                continue

            # Check comments
            is_comment = stripped.startswith("!") or stripped.startswith("#") or stripped.startswith("/*")
            if is_comment:
                tokens.append(LexicalToken(
                    line_number=line_num,
                    raw_line=raw,
                    normalized_line=stripped,
                    indent_level=0,
                    is_comment=True,
                    is_empty=False
                ))
                continue

            # Compute indentation
            indent_level = len(raw) - len(raw.lstrip())

            # Collapse internal whitespace
            norm = re.sub(r"\s+", " ", stripped)

            # Apply verified safe abbreviation expansions
            for pattern, replacement in self.SAFE_ABBREVIATIONS:
                norm = re.sub(pattern, replacement, norm, flags=re.IGNORECASE)

            tokens.append(LexicalToken(
                line_number=line_num,
                raw_line=raw,
                normalized_line=norm,
                indent_level=indent_level,
                is_comment=False,
                is_empty=False
            ))

        return tokens


lexer = Lexer()
