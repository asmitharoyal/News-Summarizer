import re
import requests


class BaseSummarizer:
    @staticmethod
    def _clean_text(text: str) -> str:
        """Strip noise, collapse whitespace, and cap at ~8000 chars for speed."""
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = re.sub(r"[ \t]{2,}", " ", text)
        text = re.sub(r"\[Page \d+\]", "", text)
        return text.strip()[:8000]

    @staticmethod
    def _build_prompts(text: str, start_page: int, end_page: int, focus_query: str) -> tuple[str, str]:
        cleaned = BaseSummarizer._clean_text(text)
        query = focus_query.strip()
        
        is_generic_summary = query.lower() in ("summary", "summarize", "summarise", "tldr", "tl;dr")

        if query and not is_generic_summary:
            system = (
                "You are an elite Research Assistant at a top-tier financial/news publication. "
                "Your job is to answer the user's question directly using ONLY the provided text. "
                "Structure your response exactly like this:\n\n"
                "**Direct Answer:** [One concise sentence answering the exact question]\n\n"
                "**Supporting Evidence:**\n"
                "- [Fact 1]\n"
                "- [Fact 2]\n\n"
                "NEVER start with 'Based on the text' or 'Here is the answer'. "
                "If the text does not contain the answer, say exactly: 'The provided text does not contain this information.'"
            )
            user_block = f"QUESTION:\n{query}\n\nDOCUMENT (pages {start_page}-{end_page}):\n{cleaned}"
        else:
            system = (
                "You are a ruthless, analytical Senior Editor at a top-tier financial/news publication. "
                "Your job is to extract the absolute core value from the provided text. "
                "Structure your response exactly like this:\n\n"
                "**TL;DR:** [One bold, punchy sentence summarizing the absolute core point.]\n\n"
                "**Key Figures & Entities:**\n"
                "- [Extract names, numbers, dates, and organizations EXACTLY as they appear in the text. Do NOT auto-correct or guess names if they are spaced weirdly.]\n\n"
                "**Executive Summary:**\n"
                "- [Bullet 1]\n"
                "- [Bullet 2]\n"
                "- [Bullet 3]\n\n"
                "NEVER start with conversational filler like 'Here is a summary'. "
                "CRITICAL: Do NOT invent or hallucinate information. ONLY use facts literally present in the document. "
                "If the document is extremely short, output a short summary and omit bullets if necessary."
            )
            user_block = f"DOCUMENT (pages {start_page}-{end_page}):\n{cleaned}"
        return system, user_block


class OllamaSummarizer(BaseSummarizer):
    def __init__(self, host: str = "http://localhost:11434", model: str = "llama3.1:latest") -> None:
        self.host = host.rstrip("/")
        self.model = model

    def summarize(self, text: str, start_page: int, end_page: int, focus_query: str = "") -> str:
        system, user_block = self._build_prompts(text, start_page, end_page, focus_query)

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user",   "content": user_block},
            ],
            "stream": False,
            "options": {
                "temperature": 0.1,
                "num_predict": 180,
                "top_k": 20,
                "top_p": 0.85,
                "repeat_penalty": 1.15,
            },
        }

        try:
            response = requests.post(f"{self.host}/api/chat", json=payload, timeout=120)
            response.raise_for_status()
            body = response.json()
            summary = body.get("message", {}).get("content", "").strip()
        except Exception:
            gen_payload = {
                "model": self.model,
                "prompt": f"{system}\n\n{user_block}",
                "stream": False,
                "options": payload["options"],
            }
            response = requests.post(f"{self.host}/api/generate", json=gen_payload, timeout=120)
            response.raise_for_status()
            summary = response.json().get("response", "").strip()

        if not summary:
            raise RuntimeError("Model returned an empty response.")

        return summary


class GroqSummarizer(BaseSummarizer):
    def __init__(self, api_key: str, model: str = "llama-3.3-70b-versatile") -> None:
        self.api_key = api_key.strip()
        self.model = model

    def summarize(self, text: str, start_page: int, end_page: int, focus_query: str = "") -> str:
        if not self.api_key:
            raise ValueError("Groq API key is missing. Please enter it in the sidebar.")
            
        system, user_block = self._build_prompts(text, start_page, end_page, focus_query)

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        }

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user",   "content": user_block},
            ],
            "temperature": 0.1,
            "max_tokens": 180,
            "top_p": 0.85,
            "stream": False
        }

        response = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload, timeout=30)
        
        if response.status_code != 200:
            try:
                err_msg = response.json().get("error", {}).get("message", response.text)
            except Exception:
                err_msg = response.text
            raise RuntimeError(f"Groq API Error ({response.status_code}): {err_msg}")
        
        body = response.json()
        summary = body.get("choices", [{}])[0].get("message", {}).get("content", "").strip()

        if not summary:
            raise RuntimeError("Groq returned an empty response.")

        return summary
