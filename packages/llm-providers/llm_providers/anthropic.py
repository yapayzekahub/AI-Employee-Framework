import os
import json
from typing import List, Dict, Any, AsyncGenerator
from anthropic import AsyncAnthropic
from llm_providers.base import LLMProvider

class AnthropicProvider(LLMProvider):
    def __init__(self, api_key: str = None, model: str = "claude-3-5-sonnet-20240620"):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.model = model
        self.client = AsyncAnthropic(api_key=self.api_key)

    async def chat(self, messages: List[Dict[str, Any]], tools: List[Dict[str, Any]] = None, **kwargs) -> Dict[str, Any]:
        # Anthropic messages API requires separating the system prompt
        system_message = ""
        filtered_messages = []
        for m in messages:
            if m["role"] == "system":
                system_message += m["content"] + "\n"
            else:
                filtered_messages.append({
                    "role": m["role"],
                    "content": m["content"]
                })

        params = {
            "model": self.model,
            "messages": filtered_messages,
            "temperature": kwargs.get("temperature", 0.3),
            "max_tokens": kwargs.get("max_tokens", 2000),
        }
        if system_message:
            params["system"] = system_message

        if tools:
            # Map tools to Anthropic tool schema format
            anthropic_tools = []
            for t in tools:
                anthropic_tools.append({
                    "name": t["name"],
                    "description": t["description"],
                    "input_schema": t.get("input_schema", {"type": "object", "properties": {}})
                })
            params["tools"] = anthropic_tools

        response = await self.client.messages.create(**params)
        
        content = ""
        tool_calls = []
        for block in response.content:
            if block.type == "text":
                content += block.text
            elif block.type == "tool_use":
                tool_calls.append({
                    "id": block.id,
                    "name": block.name,
                    "arguments": block.input
                })

        return {
            "content": content,
            "tool_calls": tool_calls,
            "usage": {
                "prompt_tokens": response.usage.input_tokens if response.usage else 0,
                "completion_tokens": response.usage.output_tokens if response.usage else 0
            }
        }

    async def stream(self, messages: List[Dict[str, Any]], tools: List[Dict[str, Any]] = None, **kwargs) -> AsyncGenerator[Dict[str, Any], None]:
        system_message = ""
        filtered_messages = []
        for m in messages:
            if m["role"] == "system":
                system_message += m["content"] + "\n"
            else:
                filtered_messages.append({
                    "role": m["role"],
                    "content": m["content"]
                })

        params = {
            "model": self.model,
            "messages": filtered_messages,
            "temperature": kwargs.get("temperature", 0.3),
            "max_tokens": kwargs.get("max_tokens", 2000),
        }
        if system_message:
            params["system"] = system_message

        async with self.client.messages.stream(**params) as stream:
            async for event in stream:
                if event.type == "text":
                    yield {"content": event.text, "tool_calls": []}

    async def embed(self, texts: List[str]) -> List[List[float]]:
        # Anthropic doesn't support embedding directly in messages API. 
        # Usually OpenAI or Voyage AI is used. We'll raise a NotImplementedError or mock it.
        raise NotImplementedError("Embeddings are not supported by AnthropicProvider directly.")

    def count_tokens(self, messages: List[Dict[str, Any]]) -> int:
        char_count = sum(len(m.get("content", "")) for m in messages)
        return char_count // 4
