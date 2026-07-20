import os
from typing import Dict, Any, List

class PromptBuilder:
    def __init__(self, agent_name: str, system_instructions: str, language: str = "en"):
        self.agent_name = agent_name
        self.system_instructions = system_instructions
        self.language = language

    def build_system_prompt(self, tools: List[Dict[str, Any]], approval_rules: List[str]) -> str:
        """
        Builds the system prompt dynamically, listing available tools and explaining approval requirements.
        """
        prompt = [
            f"You are {self.agent_name}, a helpful AI assistant. Respond in {self.language}.",
            "",
            "## System Instructions",
            self.system_instructions,
            ""
        ]

        if tools:
            prompt.append("## Available Tools")
            prompt.append("You have access to the following tools. Use them when necessary:")
            for t in tools:
                prompt.append(f"- **{t['name']}**: {t['description']}")
                prompt.append(f"  Schema: {t.get('input_schema', {})}")
            prompt.append("")

        if approval_rules:
            prompt.append("## Human Approval Rules")
            prompt.append("IMPORTANT: The following tools require explicit Human Approval before execution:")
            for rule in approval_rules:
                prompt.append(f"- {rule}")
            prompt.append("Before calling any of these tools, explain what you want to do and tell the user that this action requires their approval.")
            prompt.append("")

        prompt.append("Always output concise and structured text. If outputting data, use Markdown tables or formatting where appropriate.")
        return "\n".join(prompt)
