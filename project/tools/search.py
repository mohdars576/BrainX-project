"""
tools/search.py  —  BrainX AI Search Tool
==========================================
Priority order:
  1. Google Custom Search API  (if GOOGLE_API_KEY + GOOGLE_CSE_ID are set)
  2. Wikipedia REST API        (fixed 403 — proper User-Agent header)
  3. DuckDuckGo Instant Answer (zero-config fallback)
  4. Tavily API                (if TAVILY_API_KEY is set)

Environment variables:
  GOOGLE_API_KEY   — Google Cloud API key (enable "Custom Search API")
  GOOGLE_CSE_ID    — Programmable Search Engine ID (cx value)
  TAVILY_API_KEY   — Tavily search API key (optional)
"""

from __future__ import annotations
import os
import json
import urllib.request
import urllib.parse
import urllib.error


# ── Proper browser-like User-Agent (fixes Wikipedia 403) ─────────────
_UA = (
    "Mozilla/5.0 (compatible; BrainXBot/1.0; "
    "+https://github.com/brainx-ai) "
    "Python-urllib/3.x"
)


def _get(url: str, timeout: int = 10) -> bytes:
    """GET request with proper headers to avoid 403 errors."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": _UA,
            "Accept": "application/json",
            "Accept-Language": "en-US,en;q=0.9",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def _post(url: str, payload: dict, timeout: int = 10) -> bytes:
    """POST request with JSON body."""
    data = json.dumps(payload).encode()
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "User-Agent": _UA,
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


class SearchTool:
    """
    Multi-source search tool with automatic fallback chain.

    Usage:
        tool = SearchTool()
        result = tool.search("What is photosynthesis?")
        print(result)
    """

    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    GOOGLE_CSE_ID:  str = os.getenv("GOOGLE_CSE_ID",  "")
    TAVILY_KEY:     str = os.getenv("TAVILY_API_KEY",  "")

    GOOGLE_URL       = "https://www.googleapis.com/customsearch/v1"
    WIKI_SEARCH_URL  = "https://en.wikipedia.org/w/api.php"
    WIKI_SUMMARY_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/"
    DDG_URL          = "https://api.duckduckgo.com/"
    TAVILY_URL       = "https://api.tavily.com/search"

    def search(self, query: str, max_results: int = 3) -> str:
        """Search using the best available source with automatic fallback."""
        if self.GOOGLE_API_KEY and self.GOOGLE_CSE_ID:
            result = self._google_search(query, max_results)
            if not result.startswith("[Error]"):
                return result

        wiki = self._wikipedia_search(query)
        if not wiki.startswith("[Error]"):
            return wiki

        ddg = self._duckduckgo_search(query)
        if not ddg.startswith("[Error]") and len(ddg) > 40:
            return ddg

        if self.TAVILY_KEY:
            return self._tavily_search(query, max_results)

        return (
            f"No search results found for '{query}'. "
            "Set GOOGLE_API_KEY + GOOGLE_CSE_ID for full web search."
        )

    def search_google(self, query: str, max_results: int = 5) -> str:
        """Force Google search."""
        if not self.GOOGLE_API_KEY or not self.GOOGLE_CSE_ID:
            return (
                "[Google] Not configured. Set GOOGLE_API_KEY and "
                "GOOGLE_CSE_ID environment variables."
            )
        return self._google_search(query, max_results)

    def search_wikipedia(self, query: str) -> str:
        """Force Wikipedia search."""
        return self._wikipedia_search(query)

    def _google_search(self, query: str, max_results: int = 5) -> str:
        """
        Google Programmable Search Engine.
        Setup:
          1. https://console.cloud.google.com → enable "Custom Search API" → create key
          2. https://programmablesearchengine.google.com → create engine → copy cx ID
          3. export GOOGLE_API_KEY=your_key
          4. export GOOGLE_CSE_ID=your_cx_id
        Free tier: 100 queries/day. Paid: $5 per 1,000.
        """
        try:
            params = urllib.parse.urlencode({
                "key":  self.GOOGLE_API_KEY,
                "cx":   self.GOOGLE_CSE_ID,
                "q":    query,
                "num":  min(max_results, 10),
                "safe": "active",
            })
            raw   = _get(f"{self.GOOGLE_URL}?{params}", timeout=10)
            data  = json.loads(raw)
            items = data.get("items", [])

            if not items:
                return f"[Error] Google: No results for '{query}'."

            lines = [f"[Google Search] {query}\n"]
            for i, item in enumerate(items, 1):
                title   = item.get("title", "")
                snippet = item.get("snippet", "").replace("\n", " ")
                link    = item.get("link", "")
                lines.append(f"{i}. {title}\n   {snippet}\n   {link}")
            return "\n\n".join(lines)

        except urllib.error.HTTPError as e:
            if e.code == 403:
                return "[Error] Google 403: check API key and billing quota."
            if e.code == 429:
                return "[Error] Google 429: daily quota exceeded."
            return f"[Error] Google HTTP {e.code}: {e.reason}"
        except Exception as e:
            return f"[Error] Google search failed: {e}"

    def _wikipedia_search(self, query: str) -> str:
        """Wikipedia search — 403 fixed with proper User-Agent header."""
        try:
            search_params = urllib.parse.urlencode({
                "action":    "opensearch",
                "search":    query,
                "limit":     3,
                "format":    "json",
                "namespace": 0,
            })
            raw    = _get(f"{self.WIKI_SEARCH_URL}?{search_params}", timeout=8)
            data   = json.loads(raw)
            titles = data[1] if len(data) > 1 else []

            if not titles:
                return f"[Error] Wikipedia: no article found for '{query}'."

            for title in titles[:3]:
                try:
                    encoded = urllib.parse.quote(
                        title.replace(" ", "_"), safe="/()'!*:@,;"
                    )
                    raw2    = _get(self.WIKI_SUMMARY_URL + encoded, timeout=8)
                    summary = json.loads(raw2)
                    extract = summary.get("extract", "")
                    if not extract:
                        continue
                    page_url = (
                        summary.get("content_urls", {})
                               .get("desktop", {})
                               .get("page", "")
                    )
                    result = f"[Wikipedia] {summary.get('title', title)}\n\n{extract[:1200]}"
                    if page_url:
                        result += f"\n\nSource: {page_url}"
                    return result
                except urllib.error.HTTPError as e:
                    if e.code in (301, 302, 404):
                        continue
                    raise

            return f"[Error] Wikipedia: could not retrieve summary for '{query}'."

        except urllib.error.HTTPError as e:
            return f"[Error] Wikipedia HTTP {e.code}: {e.reason}"
        except Exception as e:
            return f"[Error] Wikipedia failed: {e}"

    def _duckduckgo_search(self, query: str) -> str:
        """DuckDuckGo Instant Answer — free, no API key needed."""
        try:
            params = urllib.parse.urlencode({
                "q":             query,
                "format":        "json",
                "no_html":       1,
                "skip_disambig": 1,
            })
            raw  = _get(f"{self.DDG_URL}?{params}", timeout=8)
            data = json.loads(raw)
            parts = []

            abstract = data.get("AbstractText", "").strip()
            if abstract:
                src  = data.get("AbstractSource", "")
                link = data.get("AbstractURL", "")
                parts.append(
                    f"[DuckDuckGo / {src}] {abstract}"
                    + (f"\nSource: {link}" if link else "")
                )

            answer = data.get("Answer", "").strip()
            if answer and answer != abstract:
                parts.append(f"Answer: {answer}")

            definition = data.get("Definition", "").strip()
            if definition and definition != abstract:
                parts.append(f"Definition ({data.get('DefinitionSource','')}): {definition}")

            topics = data.get("RelatedTopics", [])[:3]
            if not parts and topics:
                tlines = [
                    f"• {t['Text'][:200]}"
                    for t in topics
                    if isinstance(t, dict) and t.get("Text")
                ]
                if tlines:
                    parts.append(f"[DuckDuckGo] Related:\n" + "\n".join(tlines))

            return "\n\n".join(parts) if parts else f"[Error] DDG: no result for '{query}'."

        except Exception as e:
            return f"[Error] DuckDuckGo failed: {e}"

    def _tavily_search(self, query: str, max_results: int = 3) -> str:
        """Tavily AI search — real-time web, optimised for LLMs."""
        try:
            raw  = _post(
                self.TAVILY_URL,
                {
                    "api_key":        self.TAVILY_KEY,
                    "query":          query,
                    "search_depth":   "basic",
                    "max_results":    max_results,
                    "include_answer": True,
                },
                timeout=12,
            )
            data  = json.loads(raw)
            lines = [f"[Tavily] {query}\n"]
            if data.get("answer"):
                lines.append(f"Summary: {data['answer']}\n")
            for i, r in enumerate(data.get("results", []), 1):
                lines.append(
                    f"{i}. {r.get('title','')}\n"
                    f"   {r.get('content','')[:300]}\n"
                    f"   {r.get('url','')}"
                )
            return "\n\n".join(lines) if len(lines) > 1 else "No results."
        except urllib.error.HTTPError as e:
            if e.code == 401:
                return "[Error] Tavily: invalid API key."
            return f"[Error] Tavily HTTP {e.code}: {e.reason}"
        except Exception as e:
            return f"[Error] Tavily failed: {e}"


# ── Quick test ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    tool = SearchTool()
    print("=" * 56)
    print("BrainX AI — Search Tool Status")
    print("=" * 56)
    print(f"Google    : {'OK (GOOGLE_API_KEY + GOOGLE_CSE_ID set)' if tool.GOOGLE_API_KEY and tool.GOOGLE_CSE_ID else 'not configured'}")
    print(f"Wikipedia : always available (User-Agent fixed)")
    print(f"DDG       : always available (no key)")
    print(f"Tavily    : {'OK (TAVILY_API_KEY set)' if tool.TAVILY_KEY else 'not configured'}")
    print("=" * 56)
    q = sys.argv[1] if len(sys.argv) > 1 else "photosynthesis"
    print(f"\nQuery: {q}\n")
    print("--- Wikipedia ---")
    print(tool.search_wikipedia(q)[:500])
    print("\n--- DuckDuckGo ---")
    print(tool._duckduckgo_search(q)[:500])
    if tool.GOOGLE_API_KEY:
        print("\n--- Google ---")
        print(tool.search_google(q)[:500])
    print("\n--- Auto (best) ---")
    print(tool.search(q)[:700])
