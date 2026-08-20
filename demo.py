"""
demo.py — AdaptiveEdCoach Pipeline Demo

Demonstrates the full pipeline:
  Telemetry Input → Cognitive Analyzer → Concept Graph → Prompt Engine → Remediation Output

Run with:
    python demo.py
    python demo.py --student S1042 --concept recursion
"""
from __future__ import annotations

import argparse
import json
from typing import List

from adaptive_ed_coach.schemas import Telemetry, RemediationPlan
from adaptive_ed_coach.analyzer import CognitiveAnalyzer
from adaptive_ed_coach.prompt_engine import PromptEngine


# ---------------------------------------------------------------------------
# Demo Fixtures
# ---------------------------------------------------------------------------

DEMO_TELEMETRY: List[dict] = [
    # Student 001 fails "recursion" (Apply level) and "stack_frames" (Understand)
    {"student_id": "001", "concept_id": "recursion",    "score": 0.30, "bloom_level": 3, "time_spent_s": 110, "distractor_id": None},
    {"student_id": "001", "concept_id": "stack_frames", "score": 0.45, "bloom_level": 2, "time_spent_s": 75,  "distractor_id": "D_stack_heap_confusion"},
    {"student_id": "001", "concept_id": "functions",    "score": 0.85, "bloom_level": 3, "time_spent_s": 40,  "distractor_id": None},
    # Student S1042 fails discriminant and quadratic_formula
    {"student_id": "S1042", "concept_id": "quadratic_formula", "score": 0.35, "bloom_level": 3, "time_spent_s": 95, "distractor_id": "D_wrong_denominator"},
    {"student_id": "S1042", "concept_id": "discriminant",      "score": 0.40, "bloom_level": 4, "time_spent_s": 120,"distractor_id": "D_D_lt0_wrong_case"},
]


def run_pipeline(student_id: str, telemetry_list: List[Telemetry]) -> List[RemediationPlan]:
    print(f"\n{'='*60}")
    print(f"  AdaptiveEdCoach Pipeline — Student: {student_id}")
    print(f"{'='*60}")

    # Stage 1: Cognitive Analysis
    print("\n[Stage 1] Cognitive Analyzer running...")
    analyzer = CognitiveAnalyzer()
    gaps = analyzer.analyze(telemetry_list)

    if not gaps:
        print("  ✅ No concept gaps detected — student has mastered all assessed concepts.")
        return []

    print(f"  Found {len(gaps)} concept gap(s):")
    for g in gaps:
        print(f"    • [{g.severity:6s}] {g.concept_id} (Bloom L{g.bloom_level}) — {g.root_cause}")

    # Stage 2: Prompt Engine → Remediation Plans
    print("\n[Stage 2] Prompt Engine generating remediation plans...")
    engine = PromptEngine()
    plans = engine.generate(student_id=student_id, gaps=gaps)

    # Stage 3: Output
    print(f"\n[Stage 3] Remediation Output ({len(plans)} plan(s)):\n")
    for plan in plans:
        print(f"  ┌─ Concept: {plan.concept_id}")
        print(f"  │  Bloom's: {plan.bloom_label} (Level {plan.scaffold_level})")
        print(f"  │  Content: {plan.content[:120]}...")
        if plan.teacher_flag:
            print(f"  │  ⚠️  Teacher Flag: {plan.teacher_note}")
        print(f"  │  Steps ({len(plan.steps)}):")
        for step in plan.steps:
            print(f"  │    {step.step_number}. [{step.estimated_time_min}min] {step.activity}")
        print(f"  └{'─'*52}")

    return plans


def main():
    parser = argparse.ArgumentParser(description="AdaptiveEdCoach — Demo Pipeline")
    parser.add_argument("--student", default=None, help="Filter demo by student ID")
    parser.add_argument("--json", action="store_true", help="Output remediation plans as JSON")
    args = parser.parse_args()

    print("\n🧠 Executing AdaptiveEdCoach Pipeline...\n")

    # Group telemetry by student
    from collections import defaultdict
    by_student: dict[str, list[Telemetry]] = defaultdict(list)
    for raw in DEMO_TELEMETRY:
        t = Telemetry(**raw)
        by_student[t.student_id].append(t)

    target_students = [args.student] if args.student else list(by_student.keys())

    all_plans: List[RemediationPlan] = []
    for sid in target_students:
        if sid not in by_student:
            print(f"  ⚠️  Student '{sid}' not found in demo data.")
            continue
        plans = run_pipeline(sid, by_student[sid])
        all_plans.extend(plans)

    if args.json and all_plans:
        print("\n\n📄 JSON Output:")
        print(json.dumps([p.model_dump() for p in all_plans], indent=2))

    print(f"\n✅ Pipeline complete. {len(all_plans)} remediation plan(s) generated.\n")


if __name__ == "__main__":
    main()
