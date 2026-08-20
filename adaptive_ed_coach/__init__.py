"""AdaptiveEdCoach — AI-Assisted Diagnostic & Personalized Remediation Engine."""
from .schemas import Telemetry, RemediationPlan
from .concept_graph import ConceptGraph

__version__ = "1.0.0"
__all__ = ["Telemetry", "RemediationPlan", "ConceptGraph"]
