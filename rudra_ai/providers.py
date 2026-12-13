"""Local Ollama adapter. Cloud providers are disabled by approved project rules."""
import json
import urllib.request
import urllib.error

class ProviderError(RuntimeError): pass

class ChatProvider:
    def __init__(self,config):
        self.config=config
        if config.provider!="ollama":
            raise ProviderError("Rudra's approved rules disable paid/cloud APIs. Configure a local Ollama model.")

    def _post(self,url,payload,headers):
        req=urllib.request.Request(url,data=json.dumps(payload).encode("utf-8"),headers={"Content-Type":"application/json",**headers},method="POST")
        try:
            with urllib.request.urlopen(req,timeout=self.config.request_timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail=exc.read().decode("utf-8",errors="replace")[:1000]
            raise ProviderError(f"Local model HTTP {exc.code}: {detail}") from exc
        except (urllib.error.URLError,TimeoutError) as exc:
            raise ProviderError(f"Could not reach local Ollama: {exc}") from exc

    def chat(self,messages):
        c=self.config
        if c.provider!="ollama": raise ProviderError("Cloud provider use is disabled by Rudra's approved rules.")
        result=self._post(c.base_url.rstrip("/")+"/api/chat",{"model":c.model,"messages":messages,"stream":False},{})
        return result.get("message",{}).get("content","")
