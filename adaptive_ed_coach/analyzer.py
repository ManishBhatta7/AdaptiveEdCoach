"""
analyzer.py — Cognitive Analyzer: converts raw Telemetry into ConceptGaps.

Pipeline stage: [Telemetry Ingestion] → [Cognitive Analyzer]

The analyzer:
1. Identifies which concepts have scores below the mastery threshold.
2. Resolves the full prerequisite chain via the ConceptGraph DAG.
3. Assigns severity levels (High / Medium / Low) based on score + Bloom's level.
4. Returns a ranked list of ConceptGap objects for the Prompt Engine.
"""
from __future__ import annotations

from typing import List, Dict, Any

from .schemas import Telemetry, ConceptGap
from .concept_graph import ConceptGraph, DEFAULT_GRAPH

# A student is considered to have mastered a concept at this threshold
MASTERY_THRESHOLD = 0.7


class CognitiveAnalyzer:
    """
    Converts student Telemetry events into a list of prioritized ConceptGaps.

    Usage:
        analyzer = CognitiveAnalyzer()
        gaps = analyzer.analyze([telemetry1, telemetry2, ...])
    """

    def __init__(
        self,
        graph_data: Dict[str, Any] | None = None,
        mastery_threshold: float = MASTERY_THRESHOLD,
    ) -> None:
        self.graph = ConceptGraph(graph_data or DEFAULT_GRAPH)
        self.threshold = mastery_threshold

    def analyze(self, telemetry_list: List[Telemetry]) -> List[ConceptGap]:
        """
        Main entry point. Returns prioritized concept gaps for a student.

        Priority order: High severity first, then by Bloom level (lowest first,
        so foundational gaps are addressed before higher-order ones).
        """
        failed = [t for t in telemetry_list if t.score < self.threshold]
        if not failed:
            return []

        gaps: Dict[str, ConceptGap] = {}

        for telemetry in failed:
            cid = telemetry.concept_id
            # Resolve direct gap
            gaps[cid] = self._make_gap(telemetry)

            # Resolve prerequisite gaps
            prereqs = self.graph.resolve_prerequisites(cid)
            for prereq in prereqs:
                if prereq not in gaps:
                    prereq_tel = Telemetry(
                        student_id=telemetry.student_id,
                        concept_id=prereq,
                        score=0.0,  # Assumed unmastered if flagged as prereq
                        bloom_level=self.graph.get_bloom_ceiling(prereq),
                    )
                    gaps[prereq] = self._make_gap(prereq_tel, is_inferred=True)

        return self._prioritize(list(gaps.values()))

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _make_gap(self, t: Telemetry, is_inferred: bool = False) -> ConceptGap:
        severity = self._severity(t.score, t.bloom_level)
        root_cause = (
            f"Inferred missing prerequisite for mastered concept chain"
            if is_inferred
            else self._root_cause(t)
        )
        return ConceptGap(
            concept_id=t.concept_id,
            bloom_level=t.bloom_level,
            severity=severity,
            root_cause=root_cause,
            prerequisite_gaps=self.graph.resolve_prerequisites(t.concept_id),
        )

    @staticmethod
    def _severity(score: float, bloom_level: int) -> str:
        if score < 0.4 or bloom_level <= 2:
            return "High"
        if score < 0.6:
            return "Medium"
        return "Low"

    @staticmethod
    def _root_cause(t: Telemetry) -> str:
        if t.distractor_id:
            return f"Selected distractor '{t.distractor_id}' — likely misconception"
        if t.time_spent_s and t.time_spent_s > 90:
            return "Extended time suggests procedural confusion, not recall gap"
        return "Score below mastery threshold — targeted drill required"

    @staticmethod
    def _prioritize(gaps: List[ConceptGap]) -> List[ConceptGap]:
        severity_rank = {"High": 0, "Medium": 1, "Low": 2}
        return sorted(gaps, key=lambda g: (severity_rank[g.severity], g.bloom_level))
