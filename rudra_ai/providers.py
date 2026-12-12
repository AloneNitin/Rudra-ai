"""Provider adapters using Python's standard-library HTTP client."""
import json
import urllib.request
import urllib.error

class ProviderError(RuntimeError):
    pass

class ChatProvider:
    def __init__(self, config):
        self.config = config

    def _post(self, url, payload, headers):
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type":"application/json", **headers}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.config.request_timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1000]
            raise ProviderError(f"Provider HTTP {exc.code}: {detail}") from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            raise ProviderError(f"Could not reach {self.config.provider}: {exc}") from exc

    def chat(self, messages):
        p, c = self.config.provider, self.config
        if p == "ollama":
            result = self._post(c.base_url.rstrip("/") + "/api/chat", {"model":c.model,"messages":messages,"stream":False}, {})
            return result.get("message", {}).get("content", "")
        if p == "openai":
            result = self._post(c.base_url.rstrip("/") + "/chat/completions" if c.base_url else "https://api.openai.com/v1/chat/completions", {"model":c.model,"messages":messages}, {"Authorization":f"Bearer {c.api_key or ''}"})
            return result["choices"][0]["message"]["content"]
        if p == "anthropic":
            system = "\n".join(m["content"] for m in messages if m["role"] == "system")
            turns = [m for m in messages if m["role"] != "system"]
            result = self._post("https://api.anthropic.com/v1/messages", {"model":c.model,"max_tokens":2048,"system":system,"messages":turns}, {"x-api-key":c.api_key or "","anthropic-version":"2023-06-01"})
            return "".join(x.get("text", "") for x in result.get("content", []))
        if p == "gemini":
            system = "\n".join(m["content"] for m in messages if m["role"] == "system")
            contents = [{"role":"model" if m["role"] == "assistant" else "user", "parts":[{"text":m["content"]}]} for m in messages if m["role"] != "system"]
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{c.model}:generateContent?key={c.api_key or ''}"
            result = self._post(url, {"systemInstruction":{"parts":[{"text":system}]},"contents":contents}, {})
            return "".join(x.get("text", "") for x in result["candidates"][0]["content"]["parts"])
        raise ProviderError(f"Unsupported provider: {p}. Choose ollama, openai, gemini or anthropic.")
