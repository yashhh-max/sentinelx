"""
Base Parser Interface for network device configurations.
Defines BaseConfigParser and core parsing types with line-level evidence tracking.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from app.schemas.normalized_config import NormalizedSecurityConfig, ParsedLineEvidence, UnknownPatternCase


class BaseConfigParser(ABC):
    """
    Abstract base class for all deterministic network configuration parsers.
    Parsers extract structured parameters and attach line-level evidence without evaluating compliance.
    """

    vendor_name: str = "Generic"
    platform_name: str = "GenericNOS"

    @abstractmethod
    def can_parse(self, content: str) -> float:
        """
        Evaluate confidence score (0.0 to 1.0) that this parser matches the given configuration syntax.
        """
        pass

    @abstractmethod
    def parse(self, content: str, filename: str = "config.cfg") -> NormalizedSecurityConfig:
        """
        Parse raw configuration text into a NormalizedSecurityConfig schema with line-level evidence.
        """
        pass

    def extract_security_fields(self, content: str, filename: str = "config.cfg") -> Dict[str, Any]:
        """
        Helper method returning flat dictionary representation of extracted security fields.
        """
        normalized = self.parse(content, filename=filename)
        return normalized.model_dump()
