"""
concept_graph.py — Directed Acyclic Graph (DAG) for concept dependency resolution.

The ConceptGraph encodes prerequisite relationships between concepts. Given a
concept that a student has failed, it resolves the full chain of prerequisite
gaps using depth-first traversal of the DAG.

Example DAG structure:
    {
        "recursion": {
            "description": "Recursive function design and call stack behavior",
            "prereqs": ["functions", "stack_frames"],
            "bloom_ceiling": 4
        },
        "stack_frames": {
            "description": "How the call stack stores function execution contexts",
            "prereqs": ["functions", "memory_model"],
            "bloom_ceiling": 2
        },
        ...
    }
"""
from __future__ import annotations
from typing import Dict, List, Any, Optional


# ---------------------------------------------------------------------------
# Default concept graph — CS fundamentals for JEE CS / competitive exam prep
# ---------------------------------------------------------------------------
DEFAULT_GRAPH: Dict[str, Any] = {
    "variables": {
        "description": "Variable declaration, assignment, and scope",
        "prereqs": [],
        "bloom_ceiling": 2,
    },
    "memory_model": {
        "description": "Stack vs heap memory layout in program execution",
        "prereqs": ["variables"],
        "bloom_ceiling": 3,
    },
    "functions": {
        "description": "Function definition, parameters, return values",
        "prereqs": ["variables"],
        "bloom_ceiling": 3,
    },
    "stack_frames": {
        "description": "How the call stack stores function execution contexts",
        "prereqs": ["functions", "memory_model"],
        "bloom_ceiling": 2,
    },
    "recursion": {
        "description": "Recursive function design, base case, and call stack behavior",
        "prereqs": ["functions", "stack_frames"],
        "bloom_ceiling": 4,
    },
    "arrays": {
        "description": "1D/2D array indexing, traversal, and mutation",
        "prereqs": ["variables"],
        "bloom_ceiling": 3,
    },
    "sorting": {
        "description": "Comparison-based sorting algorithms (Bubble, Merge, Quick)",
        "prereqs": ["arrays"],
        "bloom_ceiling": 4,
    },
    "bst": {
        "description": "Binary Search Tree: insertion, deletion, traversal",
        "prereqs": ["recursion", "arrays"],
        "bloom_ceiling": 4,
    },
    "quadratic_formula": {
        "description": "Applying the quadratic formula to solve ax²+bx+c=0",
        "prereqs": ["discriminant"],
        "bloom_ceiling": 3,
    },
    "discriminant": {
        "description": "Computing and interpreting the discriminant D=b²-4ac",
        "prereqs": ["standard_form"],
        "bloom_ceiling": 4,
    },
    "standard_form": {
        "description": "Recognising the standard form of a quadratic equation",
        "prereqs": [],
        "bloom_ceiling": 1,
    },
}


class ConceptGraph:
    """
    Directed Acyclic Graph for concept prerequisite resolution.

    Usage:
        graph = ConceptGraph(DEFAULT_GRAPH)
        prereqs = graph.resolve_prerequisites("recursion")
        # → ["functions", "stack_frames", "variables", "memory_model"]
    """

    def __init__(self, data: Optional[Dict[str, Any]] = None) -> None:
        self.graph: Dict[str, Any] = data if data is not None else DEFAULT_GRAPH

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def resolve_prerequisites(self, concept_id: str) -> List[str]:
        """
        Return all transitive prerequisites for a concept via DFS.
        Preserves topological order (dependencies before dependents).
        """
        visited: set[str] = set()
        result: List[str] = []
        self._dfs(concept_id, visited, result)
        # Exclude the concept itself
        return [c for c in result if c != concept_id]

    def get_bloom_ceiling(self, concept_id: str) -> int:
        """Return the highest Bloom's level this concept requires."""
        return self.graph.get(concept_id, {}).get("bloom_ceiling", 1)

    def get_description(self, concept_id: str) -> str:
        """Human-readable description of a concept."""
        return self.graph.get(concept_id, {}).get(
            "description", f"No description for '{concept_id}'"
        )

    def concepts(self) -> List[str]:
        """Return all concept IDs in the graph."""
        return list(self.graph.keys())

    def is_known(self, concept_id: str) -> bool:
        """Check if a concept exists in the graph."""
        return concept_id in self.graph

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _dfs(self, concept_id: str, visited: set, result: List[str]) -> None:
        if concept_id in visited:
            return
        visited.add(concept_id)
        for prereq in self.graph.get(concept_id, {}).get("prereqs", []):
            self._dfs(prereq, visited, result)
        result.append(concept_id)
