
"""Structured data schemas for MediSync AI."""

from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class HealthAction(BaseModel):
    """Represents one extracted health action."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        str_strip_whitespace=True
    )

    category: Literal[
        "Medication",
        "Appointment",
        "Lab Test",
        "Lifestyle"
    ] = Field(
        description="Category of the extracted action."
    )

    action: str = Field(
        min_length=1,
        description="Name of the documented health action."
    )

    details: str = Field(
        description="Additional details explicitly stated in the document."
    )

    timing: str = Field(
        description="Documented date, frequency or timing."
    )

    evidence: str = Field(
        min_length=1,
        description="Exact supporting text from the original document."
    )


class ExtractionResult(BaseModel):
    """Complete structured response returned by the LLM."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    actions: list[HealthAction] = Field(
        description="List of extracted health actions."
    )
