# translation_service.py
import os
from typing import Optional

# Example using Azure Translator or OpenAI translate; implement provider-switching.
# Here I show a simple provider-agnostic wrapper.

class Translator:
    def __init__(self, provider: str = "azure", azure_key: Optional[str] = None, openai_key: Optional[str] = None):
        self.provider = provider
        self.azure_key = azure_key or os.getenv("AZURE_TRANSLATOR_KEY")
        self.openai_key = openai_key or os.getenv("OPENAI_API_KEY")

    async def detect_language(self, text: str) -> str:
        # Optionally implement detection. Quick fallback: assume input lang if not provided.
        # Implement provider call for production.
        return "auto"

    async def translate_to_en(self, text: str, src_lang: Optional[str] = None) -> str:
        if self.provider == "azure":
            # Call Azure Translator Text API (pseudo)
            # implement actual HTTP request or SDK call
            return await self._azure_translate(text, to_lang="en", from_lang=src_lang)
        else:
            # Use OpenAI for translation
            return await self._openai_translate(text, to_lang="en", from_lang=src_lang)

    async def translate_from_en(self, text: str, target_lang: str) -> str:
        if target_lang.lower().startswith("en"):
            return text
        if self.provider == "azure":
            return await self._azure_translate(text, to_lang=target_lang)
        else:
            return await self._openai_translate(text, to_lang=target_lang)

    async def _azure_translate(self, text, to_lang="en", from_lang=None):
        # Minimal example using requests
        import requests, json, os
        key = self.azure_key
        if not key:
            raise RuntimeError("Azure translator key not set")
        endpoint = os.getenv("AZURE_TRANSLATOR_ENDPOINT")  # e.g. https://api.cognitive.microsofttranslator.com
        path = "/translate?api-version=3.0"
        if from_lang:
            path += f"&from={from_lang}"
        path += f"&to={to_lang}"
        url = endpoint + path
        headers = {"Ocp-Apim-Subscription-Key": key, "Content-Type": "application/json"}
        body = [{"text": text}]
        resp = requests.post(url, headers=headers, json=body, timeout=10)
        data = resp.json()
        return data[0]["translations"][0]["text"]

    async def _openai_translate(self, text, to_lang="en", from_lang=None):
        # Use chat completion with a translation system prompt
        from openai import OpenAI
        client = OpenAI(api_key=self.openai_key)
        system = f"You are a translation assistant. Translate the user's message to {to_lang} preserving meaning."
        prompt = f"Translate to {to_lang}:\n\n{text}"
        resp = client.chat.create(model="gpt-4o-mini", messages=[{"role":"system","content":system},{"role":"user","content":prompt}])
        return resp.choices[0].message.content.strip()
