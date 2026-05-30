"""
agents/critic.py - Critic Agent
Reviews the drafted answer, scores it, and optionally improves it.
"""

from __future__ import annotations
import re


class CriticAgent:
    """
    Evaluates an answer on:
      - Length (not too short)
      - Relevance (addresses the query)
      - Quality (coherent, no obvious errors)

    Returns (approved: bool, improved_answer: str, score: float)
    """

    MIN_WORDS = 15          # reject answers shorter than this
    SCORE_THRESHOLD = 0.5   # minimum quality score to approve

    SYSTEM_HINT = (
        "You are a strict quality reviewer. "
        "Read the answer below and check if it correctly addresses the question. "
        "If it is incomplete or wrong, rewrite it to be better. "
        "Return the improved answer only."
    )

    def __init__(self, llm_fn=None):
        self.llm_fn = llm_fn

    # ──────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────
    def review(self, query: str, answer: str) -> tuple[bool, str, float]:
        """
        Returns:
            approved (bool)
            final_answer (str)   - improved if needed
            score (float 0-1)
        """
        score = self._score(query, answer)
        if score < self.SCORE_THRESHOLD:
            improved = self._improve(query, answer)
            new_score = self._score(query, improved)
            return new_score >= self.SCORE_THRESHOLD, improved, new_score
        return True, answer, score

    # ──────────────────────────────────────────
    # Scoring heuristics
    # ──────────────────────────────────────────
    def _score(self, query: str, answer: str) -> float:
        score = 1.0
        word_count = len(answer.split())

        # Penalise very short answers
        if word_count < self.MIN_WORDS:
            score -= 0.4

        # Penalise answers that look like errors
        error_phrases = ["i don't know", "i cannot", "error", "none", "n/a", "undefined"]
        if any(p in answer.lower() for p in error_phrases):
            score -= 0.3

        # Reward if key query words appear in answer
        query_keywords = set(re.findall(r'\b\w{4,}\b', query.lower()))
        answer_words = set(answer.lower().split())
        overlap = len(query_keywords & answer_words)
        if query_keywords:
            keyword_coverage = overlap / len(query_keywords)
            score += 0.2 * keyword_coverage

        return max(0.0, min(1.0, score))

    # ──────────────────────────────────────────
    # Improvement
    # ──────────────────────────────────────────
    def _improve(self, query: str, answer: str) -> str:
        if self.llm_fn:
            prompt = (
                f"{self.SYSTEM_HINT}\n\n"
                f"Question: {query}\n\n"
                f"Current Answer:\n{answer}\n\n"
                "Improved Answer:\n"
            )
            return self.llm_fn(prompt)

        # Rule-based: prepend a clarifying sentence
        return (
            f"To answer your question about '{query}': "
            + answer.strip()
        )


# ──────────────────────────────────────────────
if __name__ == "__main__":
    agent = CriticAgent()
    approved, final, score = agent.review("What is photosynthesis?", "Plants use sunlight.")
    print(f"Approved: {approved}, Score: {score:.2f}")
    print("Final:", final)
