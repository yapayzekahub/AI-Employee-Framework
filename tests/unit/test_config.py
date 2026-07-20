import os
import yaml
import tempfile
import pytest
from agent_core.config import AgentConfig

def test_load_agent_config():
    config_data = {
        "agent": {
            "id": "test-agent",
            "name": "Testy",
            "version": "0.1.0",
            "description": "A unit testing agent",
            "language": "en"
        },
        "provider": {
            "name": "openai",
            "model": "gpt-4o",
            "temperature": 0.5,
            "max_tokens": 1000
        },
        "memory": {
            "short_term": {"enabled": True, "max_messages": 10},
            "long_term": {"enabled": False, "provider": "sqlite", "retrieval_limit": 3}
        },
        "tools": ["product_search"],
        "approval": {"required_for": ["order_refund"]},
        "guardrails": {
            "pii_protection": True,
            "prompt_injection_detection": True,
            "output_validation": True
        }
    }

    with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as tmp:
        yaml.safe_dump(config_data, tmp)
        tmp_name = tmp.name

    try:
        config = AgentConfig.load_from_yaml(tmp_name)
        assert config.agent.id == "test-agent"
        assert config.agent.name == "Testy"
        assert config.provider.name == "openai"
        assert "product_search" in config.tools
        assert "order_refund" in config.approval.required_for
        assert config.guardrails.pii_protection is True
    finally:
        os.remove(tmp_name)
