from tools.base import Tool
from tools.mcp_client import MCPClient
from tools.examples import ProductSearchTool, CustomerLookupTool, CreateOrderTool

# Global registry of core tools
_REGISTRY = {
    "product_search": ProductSearchTool(),
    "customer_lookup": CustomerLookupTool(),
    "create_order": CreateOrderTool(),
}

def get_tool(name: str) -> Tool:
    if name not in _REGISTRY:
        raise KeyError(f"Tool '{name}' is not registered.")
    return _REGISTRY[name]

def register_tool(name: str, tool: Tool):
    _REGISTRY[name] = tool

def list_registered_tools() -> list:
    return [
        {
            "name": t.name,
            "description": t.description,
            "input_schema": t.input_schema,
            "requires_approval": t.requires_approval,
            "permission_level": t.permission_level
        }
        for t in _REGISTRY.values()
    ]
