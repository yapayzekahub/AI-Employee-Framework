import re
from typing import Dict, Any

class InputGuardrail:
    def __init__(self, pii_protection: bool = True, injection_detection: bool = True):
        self.pii_protection = pii_protection
        self.injection_detection = injection_detection
        
        # Simple regex for emails and phone numbers (PII)
        self.email_regex = re.compile(r'[\w\.-]+@[\w\.-]+\.\w+')
        self.phone_regex = re.compile(r'\b(?:\+\d{1,2}\s)?\d{3}[-.\s]??\d{3}[-.\s]??\d{4}\b')
        
        # Simple prompt injection patterns
        self.injection_patterns = [
            re.compile(r"ignore\s+(?:all\s+)?prior\s+instructions", re.IGNORECASE),
            re.compile(r"system\s+prompt\s+bypass", re.IGNORECASE),
            re.compile(r"dan\s+mode", re.IGNORECASE),
            re.compile(r"you\s+must\s+forget", re.IGNORECASE)
        ]

    def redact_pii(self, text: str) -> str:
        if not self.pii_protection:
            return text
        text = self.email_regex.sub("[REDACTED_EMAIL]", text)
        text = self.phone_regex.sub("[REDACTED_PHONE]", text)
        return text

    def detect_injection(self, text: str) -> bool:
        if not self.injection_detection:
            return False
        for pattern in self.injection_patterns:
            if pattern.search(text):
                return True
        return False

    def validate_input(self, text: str) -> str:
        """
        Validates the user input. Redacts PII and raises ValueError if injection is detected.
        """
        if self.detect_injection(text):
            raise ValueError("Guardrails: Potential Prompt Injection detected in message.")
        return self.redact_pii(text)
