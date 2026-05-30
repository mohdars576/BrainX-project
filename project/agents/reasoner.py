"""
agents/reasoner.py - Reasoning Agent
Combines plan + research findings to reason through the problem step-by-step.
"""

from __future__ import annotations


class ReasonerAgent:
    """
    Performs chain-of-thought reasoning given:
      - original query
      - plan (list of steps)
      - research findings (dict)
    Returns a reasoning trace (string).
    """

    SYSTEM_HINT = (
        "You are a logical reasoning assistant. "
        "Think step by step. Use the provided plan and research notes "
        "to reason through the problem carefully before forming a conclusion."
    )

    def __init__(self, llm_fn=None):
        self.llm_fn = llm_fn

    # ──────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────
    def reason(self, query: str, plan: list[str], findings: dict) -> str:
        """
        Returns a step-by-step reasoning trace.
        """
        if self.llm_fn:
            return self._llm_reason(query, plan, findings)
        return self._rule_reason(query, plan, findings)

    # ──────────────────────────────────────────
    # LLM-based reasoning
    # ──────────────────────────────────────────
    def _llm_reason(self, query: str, plan: list[str], findings: dict) -> str:
        steps_text = "\n".join(f"{i+1}. {s}" for i, s in enumerate(plan))
        notes = findings.get("raw_notes", "")
        calcs = "\n".join(str(c) for c in findings.get("calculations", []))

        prompt = (
            f"{self.SYSTEM_HINT}\n\n"
            f"User Question: {query}\n\n"
            f"Plan:\n{steps_text}\n\n"
            f"Research Notes:\n{notes}\n\n"
            f"Calculations:\n{calcs if calcs else 'None'}\n\n"
            "Reasoning (think step by step):\n"
        )
        return self.llm_fn(prompt)

    # ──────────────────────────────────────────
    # Rule-based fallback
    # ──────────────────────────────────────────
    def _rule_reason(self, query: str, plan: list[str], findings: dict) -> str:
        lines = [f"Reasoning through: '{query}'\n"]

        for i, step in enumerate(plan, 1):
            lines.append(f"Step {i}: {step}")

        notes = findings.get("raw_notes", "")
        if notes and notes != "No external tools were needed.":
            lines.append(f"\nEvidence gathered:\n{notes}")

        calcs = findings.get("calculations", [])
        if calcs:
            lines.append(f"\nCalculation results: {calcs}")

        lines.append(
            "\nConclusion: Based on the above steps and evidence, "
            "I can now formulate a comprehensive answer."
        )
        return "\n".join(lines)


# ──────────────────────────────────────────────
if __name__ == "__main__":
    agent = ReasonerAgent()
    plan = ["Understand the question", "Apply logic", "Draw conclusion"]
    findings = {"raw_notes": "Black holes have extremely strong gravity.", "calculations": []}
    trace = agent.reason("What is a black hole?", plan, findings)
    print(trace)
