"""
agents/writer.py - Writer Agent
Converts reasoning trace into a clean, human-readable answer.
"""

from __future__ import annotations


class WriterAgent:
    """
    Takes the reasoning trace and produces a polished final answer.
    """

    SYSTEM_HINT = (
        "You are a professional writer. "
        "Using the reasoning trace below, write a clear, concise, "
        "and helpful answer for the user. Avoid jargon. Be friendly."
    )

    def __init__(self, llm_fn=None):
        self.llm_fn = llm_fn

    def write(self, query: str, reasoning_trace: str) -> str:
        if self.llm_fn:
            prompt = (
                f"{self.SYSTEM_HINT}\n\n"
                f"Original Question: {query}\n\n"
                f"Reasoning Trace:\n{reasoning_trace}\n\n"
                "Final Answer:\n"
            )
            return self.llm_fn(prompt)

        # Fallback: clean up the reasoning trace
        lines = [l for l in reasoning_trace.splitlines() if l.strip()]
        # Take the last paragraph as the answer
        conclusion_lines = []
        for line in reversed(lines):
            if line.startswith("Step") or line.startswith("Reasoning"):
                break
            conclusion_lines.insert(0, line)
        answer = " ".join(conclusion_lines).strip()
        if not answer:
            answer = lines[-1] if lines else "I wasn't able to find a clear answer."
        return answer


# ──────────────────────────────────────────────
if __name__ == "__main__":
    agent = WriterAgent()
    trace = "Step 1: ...\nStep 2: ...\nConclusion: Black holes are regions of spacetime with gravity so strong that nothing can escape."
    print(agent.write("What is a black hole?", trace))
