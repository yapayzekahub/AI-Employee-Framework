from abc import ABC, abstractmethod
from typing import Dict, Any

class Tool(ABC):
    name: str
    description: str
    input_schema: Dict[str, Any]
    requires_approval: bool = False
    permission_level: str = "execute"  # read, write, execute, delete, financial, etc.

    @abstractmethod
    async def execute(self, **kwargs) -> Any:
        """
        Executes the tool with the validated arguments.
        """
        pass

    def validate_arguments(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validates arguments against the tool's input_schema.
        Can be overridden or use standard jsonschema-style checks.
        For simplicity, returns the input arguments or raises ValueError.
        """
        # Basic type checking based on schema properties
        properties = self.input_schema.get("properties", {})
        required = self.input_schema.get("required", [])

        # Check required fields
        for field in required:
            if field not in arguments:
                raise ValueError(f"Missing required parameter '{field}' for tool '{self.name}'")

        # Basic type conversion/check
        validated = {}
        for key, value in arguments.items():
            if key not in properties:
                # Extra parameters allowed but ignored or passed depending on design. Let's pass them.
                validated[key] = value
                continue
            
            prop_type = properties[key].get("type")
            if prop_type == "integer" and not isinstance(value, int):
                try:
                    validated[key] = int(value)
                except (ValueError, TypeError):
                    raise TypeError(f"Parameter '{key}' must be an integer, got {type(value)}")
            elif prop_type == "number" and not isinstance(value, (int, float)):
                try:
                    validated[key] = float(value)
                except (ValueError, TypeError):
                    raise TypeError(f"Parameter '{key}' must be a number, got {type(value)}")
            elif prop_type == "boolean" and not isinstance(value, bool):
                if str(value).lower() in ("true", "1", "yes"):
                    validated[key] = True
                elif str(value).lower() in ("false", "0", "no"):
                    validated[key] = False
                else:
                    raise TypeError(f"Parameter '{key}' must be a boolean, got {type(value)}")
            else:
                validated[key] = value

        return validated
