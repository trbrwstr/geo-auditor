import asyncio
from typing import List, Dict
import httpx
from backend.config import settings

QUERY_TEMPLATES = [
    "What is {brand} and what do they do?",
    "Compare {brand} to its competitors",
    "Best {industry} tools: {brand} alternatives",
    "Is {brand} worth it? Review and opinions",
    "What are the pros and cons of {brand}?",
    "Who are the top companies in {industry} including {brand}?",
    "{brand} vs top competitors in {industry}",
    "Expert recommendations for {industry} software",
]

COMPETITOR_TEMPLATES = [
    "{brand} vs {competitor}",
    "Compare {brand} and {competitor} for {industry}",
    "Which is better: {brand} or {competitor}?",
]


def _build_queries(brand: str, industry: str, competitors: List[str], keywords: List[str]) -> List[Dict]:
    queries = []
    for tmpl in QUERY_TEMPLATES:
        q = tmpl.format(brand=brand, industry=industry or "the industry")
        queries.append({"text": q, "type": "brand_discovery"})
    for comp in competitors:
        for tmpl in COMPETITOR_TEMPLATES:
            q = tmpl.format(brand=brand, competitor=comp, industry=industry or "the industry")
            queries.append({"text": q, "type": "competitive_comparison"})
    for kw in keywords:
        queries.append({"text": f"{brand} {kw}", "type": "keyword"})
    return queries


class OpenAIEngine:
    def __init__(self):
        self.api_key = settings.openai_api_key
        self.client = httpx.AsyncClient(timeout=60.0)

    async def query(self, prompt: str, model: str = "gpt-4o-mini") -> str:
        if not self.api_key:
            return ""
        try:
            resp = await self.client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.3,
                    "max_tokens": 1200,
                },
            )
            data = resp.json()
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            return f"[OpenAI Error: {e}]"


class AnthropicEngine:
    def __init__(self):
        self.api_key = settings.anthropic_api_key
        self.client = httpx.AsyncClient(timeout=60.0)

    async def query(self, prompt: str, model: str = "claude-3-haiku-20240307") -> str:
        if not self.api_key:
            return ""
        try:
            resp = await self.client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": self.api_key,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "max_tokens": 1200,
                    "messages": [{"role": "user", "content": prompt}],
                },
            )
            data = resp.json()
            if "content" in data and len(data["content"]) > 0:
                return data["content"][0]["text"]
            return f"[Anthropic Error: {data.get('error', resp.text)}]"
        except Exception as e:
            return f"[Anthropic Error: {e}]"


class GeminiEngine:
    def __init__(self):
        self.api_key = settings.google_api_key
        self.client = httpx.AsyncClient(timeout=60.0)

    async def query(self, prompt: str, model: str = "gemini-1.5-flash") -> str:
        if not self.api_key:
            return ""
        try:
            url = (
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
                f"?key={self.api_key}"
            )
            resp = await self.client.post(
                url,
                headers={"Content-Type": "application/json"},
                json={"contents": [{"parts": [{"text": prompt}]}]},
            )
            data = resp.json()
            if "candidates" in data and len(data["candidates"]) > 0:
                parts = data["candidates"][0]["content"]["parts"]
                return "".join(p.get("text", "") for p in parts)
            return f"[Gemini Error: {data.get('error', resp.text)}]"
        except Exception as e:
            return f"[Gemini Error: {e}]"


class LLMOrchestrator:
    def __init__(self):
        self.openai = OpenAIEngine()
        self.anthropic = AnthropicEngine()
        self.gemini = GeminiEngine()

    async def run_audit(self, brand: str, industry: str, competitors: List[str], keywords: List[str]) -> List[Dict]:
        queries = _build_queries(brand, industry, competitors, keywords)
        results = []
        semaphore = asyncio.Semaphore(6)

        async def fetch(source: str, engine, q: Dict):
            async with semaphore:
                text = await engine.query(q["text"])
                if text and not text.startswith("["):
                    return {
                        "source": source,
                        "query_text": q["text"],
                        "query_type": q["type"],
                        "raw_response": text,
                        "response_metadata": {"model": getattr(engine, "model", "default")},
                    }
                return None

        tasks = []
        for q in queries:
            tasks.append(fetch("openai", self.openai, q))
            tasks.append(fetch("anthropic", self.anthropic, q))
            tasks.append(fetch("gemini", self.gemini, q))

        outputs = await asyncio.gather(*tasks)
        for out in outputs:
            if out:
                results.append(out)
        return results
