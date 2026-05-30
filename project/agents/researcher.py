"""
agents/researcher.py - Research Agent
Decides which tools to call and gathers information relevant to each step.
"""

from __future__ import annotations
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from tools.search import SearchTool
from tools.calculator import CalculatorTool


class ResearcherAgent:
    """
    Given a plan (list of steps) and the original query,
    runs appropriate tools and returns a dict of findings.
    """

    def __init__(self, llm_fn=None):
        self.search_tool = SearchTool()
        self.calc_tool = CalculatorTool()
        self.llm_fn = llm_fn

    # ──────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────
    def research(self, query: str, plan: list[str]) -> dict:
        """
        Returns:
            {
                "search_results": [...],
                "calculations":   [...],
                "raw_notes":      str,
            }
        """
        findings = {"search_results": [], "calculations": [], "raw_notes": ""}
        notes = []

        for step in plan:
            s = step.lower()

            # Decide tool based on keywords in step
            if any(k in s for k in ["search", "find", "look up", "research", "gather", "fetch", "wikipedia"]):
                result = self.search_tool.search(query)
                findings["search_results"].append(result)
                notes.append(f"[Search] {result[:300]}")

            elif any(k in s for k in ["calculat", "compute", "math", "solve", "equation", "number"]):
                # Extract any math expression from the query
                import re
                expr = re.search(r'[\d\s\+\-\*\/\^\(\)\.]+', query)
                if expr:
                    result = self.calc_tool.calculate(expr.group())
                    findings["calculations"].append(result)
                    notes.append(f"[Calc] {expr.group()} = {result}")

        findings["raw_notes"] = "\n".join(notes) if notes else "No external tools were needed."
        return findings


# ──────────────────────────────────────────────
if __name__ == "__main__":
    agent = ResearcherAgent()
    plan = ["Search for information about black holes", "Summarise key facts"]
    findings = agent.research("What is a black hole?", plan)
    print(findings["raw_notes"])
