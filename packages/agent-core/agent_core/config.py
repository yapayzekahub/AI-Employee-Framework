import os
import yaml
from typing import List, Optional
from pydantic import BaseModel, Field

class AgentMetadata(BaseModel):
    id: str
    name: str
    version: str = "0.1.0"
    description: Optional[str] = None
    language: str = "en"

class ProviderConfig(BaseModel):
    name: str
    model: str = "default"
    temperature: float = 0.3
    max_tokens: int = 2000

class ShortTermMemoryConfig(BaseModel):
    enabled: bool = True
    max_messages: int = 20

class LongTermMemoryConfig(BaseModel):
    enabled: bool = True
    provider: str = "sqlite"
    retrieval_limit: int = 5

class MemoryConfig(BaseModel):
    short_term: ShortTermMemoryConfig = Field(default_factory=ShortTermMemoryConfig)
    long_term: LongTermMemoryConfig = Field(default_factory=LongTermMemoryConfig)

class ApprovalConfig(BaseModel):
    required_for: List[str] = Field(default_factory=list)

class GuardrailsConfig(BaseModel):
    pii_protection: bool = True
    prompt_injection_detection: bool = True
    output_validation: bool = True

class AgentConfig(BaseModel):
    agent: AgentMetadata
    provider: ProviderConfig
    memory: MemoryConfig = Field(default_factory=MemoryConfig)
    tools: List[str] = Field(default_factory=list)
    approval: ApprovalConfig = Field(default_factory=ApprovalConfig)
    guardrails: GuardrailsConfig = Field(default_factory=GuardrailsConfig)

    @classmethod
    def load_from_yaml(cls, path: str) -> "AgentConfig":
        if not os.path.exists(path):
            raise FileNotFoundError(f"Agent config file not found at {path}")
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return cls(**data)
