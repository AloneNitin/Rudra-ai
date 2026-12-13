from dataclasses import dataclass
import os

@dataclass(frozen=True)
class RudraConfig:
    provider: str = "ollama"
    model: str = "llama3.2:3b"
    base_url: str = "http://localhost:11434"
    api_key: str | None = None
    memory_path: str = "rudra_memory.sqlite3"
    memory_key: str | None = None
    knowledge_path: str = "rudra_knowledge.sqlite3"
    request_timeout: int = 60
    language: str = "auto"

    @classmethod
    def from_env(cls):
        provider=os.getenv("RUDRA_PROVIDER","ollama").lower()
        defaults={"ollama":"llama3.2:3b","openai":"gpt-4o-mini","gemini":"gemini-2.0-flash","anthropic":"claude-3-5-haiku-latest"}
        return cls(provider=provider,model=os.getenv("RUDRA_MODEL",defaults.get(provider,"llama3.2:3b")),
            base_url=os.getenv("RUDRA_BASE_URL","http://localhost:11434" if provider=="ollama" else ""),
            api_key=os.getenv("RUDRA_API_KEY") or os.getenv({"openai":"OPENAI_API_KEY","gemini":"GEMINI_API_KEY","anthropic":"ANTHROPIC_API_KEY"}.get(provider,"RUDRA_API_KEY")),
            memory_path=os.getenv("RUDRA_MEMORY_PATH","rudra_memory.sqlite3"),
            memory_key=os.getenv("RUDRA_MEMORY_KEY"),
            knowledge_path=os.getenv("RUDRA_KNOWLEDGE_PATH","rudra_knowledge.sqlite3"),
            request_timeout=int(os.getenv("RUDRA_TIMEOUT","60")))
