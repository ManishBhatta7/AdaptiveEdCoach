"""
prompt_engine.py — Scaffolding Prompt Engine.

Pipeline stage: [Concept Graph Resolver] → [Scaffolding Prompt Engine] → [Remediation Output]

Builds structured LLM prompts from ConceptGaps and calls either:
  - Google Gemini API (gemini-1.5-flash, default)
  - OpenAI API (gpt-4o, fallback)

If no API key is available, falls back to template-based offline remediation.
"""
from __future__ import annotations

import os
from typing import List, Optional

from .schemas import ConceptGap, RemediationPlan, RemediationStep
from .concept_graph import ConceptGraph, DEFAULT_GRAPH


BLOOM_LABELS = {
    1: "Remember",
    2: "Understand",
    3: "Apply",
    4: "Analyze",
    5: "Evaluate",
    6: "Create",
}

OFFLINE_TEMPLATES = {
    1: "RECALL DRILL: Define '{concept}' in your own words. List 3 key properties.",
    2: "EXPLANATION: Explain '{concept}' as if teaching a peer. Use one real-world analogy.",
    3: "WORKED EXAMPLE: Solve a step-by-step problem involving '{concept}'. Show all intermediate states.",
    4: "DEBUG TASK: Here is broken code/logic involving '{concept}'. Identify the error and explain why it occurs.",
    5: "TRADE-OFF ANALYSIS: Compare two approaches to '{concept}'. Justify when you would choose each.",
    6: "DESIGN CHALLENGE: Design a system/solution that applies '{concept}'. Specify your assumptions.",
}


class PromptEngine:
    """
    Builds Gemini/OpenAI prompts from ConceptGaps and returns RemediationPlans.

    Usage:
        engine = PromptEngine()
        plans = engine.generate(student_id="S1042", gaps=gaps)
    """

    def __init__(
        self,
        gemini_api_key: Optional[str] = None,
        openai_api_key: Optional[str] = None,
        graph_data=None,
    ) -> None:
        self.gemini_key = gemini_api_key or os.getenv("GEMINI_API_KEY")
        self.openai_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        self.graph = ConceptGraph(graph_data or DEFAULT_GRAPH)

    def generate(self, student_id: str, gaps: List[ConceptGap]) -> List[RemediationPlan]:
        """Generate one RemediationPlan per ConceptGap."""
        plans = []
        for gap in gaps:
            content = self._generate_content(gap)
            steps = self._build_steps(gap)
            plan = RemediationPlan(
                student_id=student_id,
                concept_id=gap.concept_id,
                scaffold_level=gap.bloom_level,
                content=content,
                gaps=[gap],
                steps=steps,
                teacher_flag=gap.severity == "High",
                teacher_note=(
                    f"Student needs intervention on '{gap.concept_id}' "
                    f"({gap.severity} severity, Bloom's {BLOOM_LABELS[gap.bloom_level]})"
                    if gap.severity == "High"
                    else None
                ),
            )
            plans.append(plan)
        return plans

    # ------------------------------------------------------------------
    # Content generation (LLM or offline fallback)
    # ------------------------------------------------------------------

    def _generate_content(self, gap: ConceptGap) -> str:
        prompt = self._build_prompt(gap)

        if self.gemini_key:
            return self._call_gemini(prompt)
        if self.openai_key:
            return self._call_openai(prompt)
        return self._offline_fallback(gap)

    def _build_prompt(self, gap: ConceptGap) -> str:
        prereq_str = ", ".join(gap.prerequisite_gaps) if gap.prerequisite_gaps else "none"
        return f"""You are an expert CS/Math tutor generating remediation for a student.

STUDENT DEFICIT:
- Concept: {gap.concept_id}
- Description: {self.graph.get_description(gap.concept_id)}
- Bloom's Level: {BLOOM_LABELS[gap.bloom_level]} (Level {gap.bloom_level})
- Severity: {gap.severity}
- Root Cause: {gap.root_cause or "Unknown"}
- Missing Prerequisites: {prereq_str}

TASK:
Generate a targeted remediation activity at Bloom's {BLOOM_LABELS[gap.bloom_level]} level.
Include:
1. A concise re-teaching explanation (2-3 sentences)
2. One worked example or analogy
3. Two practice questions (with answers)
4. A teacher note if intervention is needed

Keep language accessible for a high school / first-year college student."""

    def _call_gemini(self, prompt: str) -> str:
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.gemini_key)
            model = genai.GenerativeModel("gemini-1.5-flash")
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"[Gemini API error: {e}]\n\n{self._offline_fallback_prompt(prompt)}"

    def _call_openai(self, prompt: str) -> str:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.openai_key)
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=800,
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"[OpenAI API error: {e}]\n\n{self._offline_fallback_prompt(prompt)}"

    def _offline_fallback(self, gap: ConceptGap) -> str:
        template = OFFLINE_TEMPLATES.get(gap.bloom_level, OFFLINE_TEMPLATES[1])
        return template.format(concept=gap.concept_id)

    @staticmethod
    def _offline_fallback_prompt(prompt: str) -> str:
        return f"[Offline mode — prompt that would be sent to LLM:]\n{prompt}"

    # ------------------------------------------------------------------
    # Remediation step builder
    # ------------------------------------------------------------------

    def _build_steps(self, gap: ConceptGap) -> List[RemediationStep]:
        steps = []
        if gap.prerequisite_gaps:
            steps.append(RemediationStep(
                step_number=1,
                activity=f"Review prerequisite concepts: {', '.join(gap.prerequisite_gaps)}",
                resource_type="Prerequisite drill worksheet",
                bloom_level=1,
                estimated_time_min=10,
            ))
        steps.append(RemediationStep(
            step_number=len(steps) + 1,
            activity=f"Re-teaching: {self.graph.get_description(gap.concept_id)}",
            resource_type="Worked example + concept map",
            bloom_level=gap.bloom_level,
            estimated_time_min=15,
        ))
        steps.append(RemediationStep(
            step_number=len(steps) + 1,
            activity=f"Practice: 3 targeted questions on '{gap.concept_id}'",
            resource_type="Diagnostic question set",
            bloom_level=gap.bloom_level,
            estimated_time_min=10,
        ))
        steps.append(RemediationStep(
            step_number=len(steps) + 1,
            activity="Re-assessment: 2 questions matching original test format",
            resource_type="Summative mini-quiz",
            bloom_level=gap.bloom_level,
            estimated_time_min=5,
        ))
        return steps
