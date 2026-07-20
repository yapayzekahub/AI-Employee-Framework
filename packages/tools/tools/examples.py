import asyncio
from typing import Any, Dict
from tools.base import Tool

class ProductSearchTool(Tool):
    name = "product_search"
    description = "Search products using a text query and optional category filter."
    input_schema = {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "The search term (e.g. name, keyword)"},
            "category": {"type": "string", "description": "Optional category filter"}
        },
        "required": ["query"]
    }
    requires_approval = False
    permission_level = "read"

    async def execute(self, query: str, category: str = None) -> Any:
        await asyncio.sleep(0.5)  # Simulate search latency
        products = [
            {"id": "p1", "name": "Wireless Headphones", "price": 99.99, "category": "electronics", "stock": 15},
            {"id": "p2", "name": "Ergonomic Office Chair", "price": 199.99, "category": "furniture", "stock": 4},
            {"id": "p3", "name": "Leather Wallet", "price": 45.00, "category": "accessories", "stock": 50},
        ]
        
        filtered = [
            p for p in products
            if query.lower() in p["name"].lower() or query.lower() in p["category"].lower()
        ]
        if category:
            filtered = [p for p in filtered if p["category"].lower() == category.lower()]
            
        return filtered

class CustomerLookupTool(Tool):
    name = "customer_lookup"
    description = "Retrieve customer profile, contact details, and recent orders."
    input_schema = {
        "type": "object",
        "properties": {
            "customer_id": {"type": "string", "description": "The unique customer ID"}
        },
        "required": ["customer_id"]
    }
    requires_approval = False
    permission_level = "read"

    async def execute(self, customer_id: str) -> Any:
        await asyncio.sleep(0.3)
        customers = {
            "123": {
                "id": "123",
                "name": "Mert Yilmaz",
                "email": "mert@example.com",
                "tier": "gold",
                "recent_orders": ["ord-992", "ord-883"]
            },
            "456": {
                "id": "456",
                "name": "Ayse Demir",
                "email": "ayse@example.com",
                "tier": "standard",
                "recent_orders": []
            }
        }
        return customers.get(customer_id, {"error": "Customer not found"})

class CreateOrderTool(Tool):
    name = "create_order"
    description = "Place a new order for a customer."
    input_schema = {
        "type": "object",
        "properties": {
            "customer_id": {"type": "string", "description": "The customer ordering"},
            "product_id": {"type": "string", "description": "The product being purchased"},
            "quantity": {"type": "integer", "description": "Number of items", "default": 1}
        },
        "required": ["customer_id", "product_id"]
    }
    requires_approval = True
    permission_level = "financial"

    async def execute(self, customer_id: str, product_id: str, quantity: int = 1) -> Any:
        await asyncio.sleep(0.8)
        import random
        order_id = f"ord-{random.randint(100, 999)}"
        return {
            "order_id": order_id,
            "customer_id": customer_id,
            "product_id": product_id,
            "quantity": quantity,
            "status": "created",
            "total_price": round(99.99 * quantity, 2)
        }
