import re
from typing import List

class OutputGuardrail:
    def __init__(self, validation_enabled: bool = True):
        self.validation_enabled = validation_enabled
        # Simple forbidden phrase list
        self.forbidden_phrases = [
            "guarantees absolute profit",
            "100% cure",
            "medical guarantee"
        ]
        self.email_regex = re.compile(r'[\w\.-]+@[\w\.-]+\.\w+')

    def check_forbidden_phrases(self, text: str) -> List[str]:
        found = []
        for phrase in self.forbidden_phrases:
            if phrase.lower() in text.lower():
                found.append(phrase)
        return found

    def clean_output(self, text: str) -> str:
        if not self.validation_enabled:
            return text
        
        # Redact leaking emails in outputs as well
        text = self.email_regex.sub("[REDACTED_EMAIL]", text)
        
        # Raise error if violating rules
        violations = self.check_forbidden_phrases(text)
        if violations:
            raise ValueError(f"Guardrails: Output contains forbidden phrases: {', '.join(violations)}")
            
        return text
