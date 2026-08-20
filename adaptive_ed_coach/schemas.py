"""
schemas.py — Pydantic data models for AdaptiveEdCoach.

Telemetry: Captures raw student assessment data per concept.
RemediationPlan: Structured output aligning to Bloom's Taxonomy scaffold level.
"""
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional


class Telemetry(BaseModel):
    """
    Raw student telemetry from a single assessment event.

    Fields:
        student_id   : Unique student identifier (e.g., "S1042")
        concept_id   : The concept being assessed (e.g., "recursion")
        score        : Normalized score in [0.0, 1.0]
        distractor_id: ID of the wrong answer chosen, if any (for misconception mapping)
        bloom_level  : Bloom's Taxonomy level of the question (1=Remember … 6=Create)
        time_spent_s : Time the student spent on this question (seconds)
    """
    student_id: str
    concept_id: str
    score: float = Field(ge=0.0, le=1.0)
    distractor_id: Optional[str] = None
    bloom_level: int = Field(default=1, ge=1, le=6)
    time_spent_s: Optional[float] = None

    @field_validator("score")
    @classmethod
    def round_score(cls, v: float) -> float:
        return round(v, 4)


class ConceptGap(BaseModel):
    """A single identified concept gap for a student."""
    concept_id: str
    bloom_level: int
    severity: str  # "High" | "Medium" | "Low"
    root_cause: Optional[str] = None
    prerequisite_gaps: List[str] = []


class RemediationStep(BaseModel):
    """A single step in a remediation plan."""
    step_number: int
    activity: str
    resource_type: str
    bloom_level: int
    estimated_time_min: int


class RemediationPlan(BaseModel):
    """
    Full personalized remediation plan for a student.

    scaffold_level maps to Bloom's Taxonomy:
        1 → Remember  : Basic definitions & terminology recall
        2 → Understand : Conceptual explanation & re-teaching
        3 → Apply      : Procedural application in standard contexts
        4 → Analyze    : Debugging, pattern identification
        5 → Evaluate   : Justification & trade-off reasoning
        6 → Create     : Open-ended design & synthesis tasks
    """
    student_id: str
    concept_id: str
    scaffold_level: int = Field(ge=1, le=6)
    content: str
    gaps: List[ConceptGap] = []
    steps: List[RemediationStep] = []
    teacher_flag: bool = False
    teacher_note: Optional[str] = None

    @property
    def bloom_label(self) -> str:
        labels = {1: "Remember", 2: "Understand", 3: "Apply",
                  4: "Analyze", 5: "Evaluate", 6: "Create"}
        return labels.get(self.scaffold_level, "Unknown")
