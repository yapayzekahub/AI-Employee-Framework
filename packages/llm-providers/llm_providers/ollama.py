import os
import json
import httpx
from typing import List, Dict, Any, AsyncGenerator
from llm_providers.base import LLMProvider

class OllamaProvider(LLMProvider):
    def __init__(self, host: str = None, model: str = "llama3"):
        self.host = host or os.getenv("OLLAMA_HOST", "http://localhost:11434")
        self.model = model

    async def chat(self, messages: List[Dict[str, Any]], tools: List[Dict[str, Any]] = None, **kwargs) -> Dict[str, Any]:
        url = f"{self.host}/api/chat"
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": kwargs.get("temperature", 0.3),
                "num_predict": kwargs.get("max_tokens", 2000)
            }
        }
        
        if tools:
            # Format tools for Ollama schema if model supports it
            payload["tools"] = [
                {
                    "type": "function",
                    "function": {
                        "name": t["name"],
                        "description": t["description"],
                        "parameters": t.get("input_schema", {"type": "object", "properties": {}})
                    }
                }
                for t in tools
            ]

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
            
            message = data.get("message", {})
            content = message.get("content", "")
            
            tool_calls = []
            if "tool_calls" in message:
                for tc in message["tool_calls"]:
                    func = tc.get("function", {})
                    tool_calls.append({
                        "id": tc.get("id", ""),
                        "name": func.get("name", ""),
                        "arguments": func.get("arguments", {})
                    })
                    
            return {
                "content": content,
                "tool_calls": tool_calls,
                "usage": {
                    "prompt_tokens": data.get("prompt_eval_count", 0),
                    "completion_tokens": data.get("eval_count", 0)
                }
            }

    async def stream(self, messages: List[Dict[str, Any]], tools: List[Dict[str, Any]] = None, **kwargs) -> AsyncGenerator[Dict[str, Any], None]:
        url = f"{self.host}/api/chat"
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": True,
            "options": {
                "temperature": kwargs.get("temperature", 0.3)
            }
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream("POST", url, json=payload) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line:
                        continue
                    chunk = json.loads(line)
                    content = chunk.get("message", {}).get("content", "")
                    if content:
                        yield {"content": content, "tool_calls": []}

    async def embed(self, texts: List[str]) -> List[List[float]]:
        url = f"{self.host}/api/embed"
        embeddings = []
        async with httpx.AsyncClient(timeout=30.0) as client:
            for text in texts:
                payload = {
                    "model": self.model,
                    "input": text
                }
                # Check for /api/embed (preferred in Ollama) or fallback to /api/embeddings
                try:
                    response = await client.post(url, json=payload)
                    response.raise_for_status()
                    data = response.json()
                    embeddings.append(data["embeddings"][0])
                except Exception:
                    # Fallback to older /api/embeddings
                    alt_url = f"{self.host}/api/embeddings"
                    payload_alt = {
                        "model": self.model,
                        "prompt": text
                    }
                    response = await client.post(alt_url, json=payload_alt)
                    response.raise_for_status()
                    data = response.json()
                    embeddings.append(data["embedding"])
                    
        return embeddings

    def count_tokens(self, messages: List[Dict[str, Any]]) -> int:
        char_count = sum(len(m.get("content", "")) for m in messages)
        return char_count // 4
