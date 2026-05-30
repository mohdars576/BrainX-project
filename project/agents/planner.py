"""
agents/planner.py - Planner Agent
Breaks a user query into a clear, ordered list of steps.
Uses the local GPT model (or falls back to simple heuristics).
"""

from __future__ import annotations
import re


class PlannerAgent:
    """
    Decomposes the user's question into an actionable plan.
    Returns a list of step strings.
    """

    SYSTEM_HINT = (
        "You are a planning assistant. "
        "Break the user's question into clear numbered steps. "
        "Be concise. Each step should be actionable."
    )

    def __init__(self, llm_fn=None):
        """
        llm_fn: callable(prompt: str) -> str
            If provided, uses the language model to generate plans.
            If None, falls back to a rule-based planner.
        """
        self.llm_fn = llm_fn

    # ──────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────
    def plan(self, user_query: str) -> list[str]:
        """Return an ordered list of step strings."""
        if self.llm_fn:
            return self._llm_plan(user_query)
        return self._rule_plan(user_query)

    # ──────────────────────────────────────────
    # LLM-based planning
    # ──────────────────────────────────────────
    def _llm_plan(self, query: str) -> list[str]:
        prompt = (
            f"{self.SYSTEM_HINT}\n\n"
            f"User question: {query}\n\n"
            "Steps:\n"
        )
        raw = self.llm_fn(prompt)
        return self._parse_steps(raw)

    @staticmethod
    def _parse_steps(text: str) -> list[str]:
        """Extract numbered steps from model output."""
        lines = text.strip().splitlines()
        steps = []
        for line in lines:
            line = line.strip()
            # Match "1. ...", "Step 1:", "- ..." etc.
            match = re.match(r'^(?:\d+[.):\s]+|[-*]\s+|step\s*\d*[.:]\s*)(.*)', line, re.IGNORECASE)
            if match:
                step = match.group(1).strip()
                if step:
                    steps.append(step)
        # Fallback: just return non-empty lines
        if not steps:
            steps = [l.strip() for l in lines if l.strip()]
        return steps or ["Understand the question", "Research the topic", "Formulate an answer"]

    # ──────────────────────────────────────────
    # Rule-based fallback
    # ──────────────────────────────────────────
    def _rule_plan(self, query: str) -> list[str]:
        q = query.lower()
        if any(w in q for w in ["calculate", "compute", "solve", "math", "equation"]):
            return [
                "Identify all numbers and operations in the question",
                "Apply the correct mathematical rules",
                "Calculate the result step by step",
                "Verify the answer",
            ]
        if any(w in q for w in ["what is", "who is", "define", "explain", "describe"]):
            return [
                "Identify the key concept or entity being asked about",
                "Search memory / knowledge base for relevant facts",
                "Summarise the findings clearly",
            ]
        if any(w in q for w in ["how to", "steps to", "guide", "tutorial"]):
            return [
                "Understand what the user wants to achieve",
                "Retrieve relevant procedural knowledge",
                "List the required steps in order",
                "Add helpful tips or caveats",
            ]
        # Generic plan
        return [
            "Understand and rephrase the question",
            "Gather relevant information",
            "Reason through the problem",
            "Compose a clear answer",
            "Review and refine the answer",
        ]


# ──────────────────────────────────────────────
if __name__ == "__main__":
    agent = PlannerAgent()
    q = "How do I train a neural network on custom data?"
    plan = agent.plan(q)
    print("Plan:")
    for i, step in enumerate(plan, 1):
        print(f"  {i}. {step}")
