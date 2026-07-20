from abc import ABC, abstractmethod
from typing import List, Dict, Any, AsyncGenerator

class LLMProvider(ABC):
    @abstractmethod
    async def chat(self, messages: List[Dict[str, Any]], tools: List[Dict[str, Any]] = None, **kwargs) -> Dict[str, Any]:
        """
        Send a chat messages history request, optionally including tools.
        Returns a dict containing:
          - 'content': text reply
          - 'tool_calls': optional list of dicts specifying tool calls (name, arguments)
          - 'usage': token usage metadata (prompt_tokens, completion_tokens)
        """
        pass

    @abstractmethod
    async def stream(self, messages: List[Dict[str, Any]], tools: List[Dict[str, Any]] = None, **kwargs) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Streams response chunks.
        """
        pass

    @abstractmethod
    async def embed(self, texts: List[str]) -> List[List[float]]:
        """
        Generates semantic embeddings for a list of strings.
        """
        pass

    @abstractmethod
    def count_tokens(self, messages: List[Dict[str, Any]]) -> int:
        """
        Counts the token count of a given messages input.
        """
        pass
