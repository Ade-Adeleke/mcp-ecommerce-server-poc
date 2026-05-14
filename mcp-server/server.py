import asyncio
import json
import logging
from typing import Any, Sequence
import httpx
from mcp.server import Server, NotificationOptions
from mcp.server.models import InitializationOptions
import mcp.server.stdio
import mcp.types as types
from config import API_BASE_URL, API_TIMEOUT, LOW_STOCK_THRESHOLD, API_KEY

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ecommerce_mcp")

server = Server("ecommerce-mcp-server")

default_headers = {"X-API-Key": API_KEY} if API_KEY else None

http_client = httpx.AsyncClient(
    base_url=API_BASE_URL,
    timeout=API_TIMEOUT,
    headers=default_headers,
)


async def make_api_request(method: str, endpoint: str, **kwargs) -> dict:
    """Make HTTP request to the e-commerce API"""
    try:
        logger.info("Calling API %s %s", method.upper(), endpoint)
        response = await http_client.request(method, endpoint, **kwargs)
        logger.info("API %s %s -> %s", method.upper(), endpoint, response.status_code)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        logger.error("API request failed: %s %s error=%s", method.upper(), endpoint, e)
        raise Exception(f"API request failed: {str(e)}")


@server.list_resources()
async def handle_list_resources() -> list[types.Resource]:
    """List available e-commerce resources"""
    return [
        types.Resource(
            uri="products://all",
            name="All Products",
            description="Complete product catalog with inventory",
            mimeType="application/json",
        ),
        types.Resource(
            uri="categories://list",
            name="Product Categories",
            description="List of all product categories",
            mimeType="application/json",
        ),
        types.Resource(
            uri="orders://recent",
            name="Recent Orders",
            description="List of recent orders",
            mimeType="application/json",
        ),
        types.Resource(
            uri="customers://all",
            name="All Customers",
            description="Customer directory",
            mimeType="application/json",
        ),
    ]


@server.read_resource()
async def handle_read_resource(uri: types.AnyUrl) -> str:
    """Read e-commerce resource data"""
    uri_str = str(uri)
    
    if uri_str == "products://all":
        data = await make_api_request("GET", "/products")
        return json.dumps(data, indent=2)
    
    elif uri_str == "categories://list":
        data = await make_api_request("GET", "/categories")
        return json.dumps(data, indent=2)
    
    elif uri_str == "orders://recent":
        data = await make_api_request("GET", "/orders", params={"limit": 50})
        return json.dumps(data, indent=2)
    
    elif uri_str == "customers://all":
        data = await make_api_request("GET", "/customers")
        return json.dumps(data, indent=2)
    
    elif uri_str.startswith("products://"):
        product_id = uri_str.split("://")[1]
        data = await make_api_request("GET", f"/products/{product_id}")
        return json.dumps(data, indent=2)
    
    elif uri_str.startswith("orders://"):
        order_id = uri_str.split("://")[1]
        if order_id != "recent":
            data = await make_api_request("GET", f"/orders/{order_id}")
            return json.dumps(data, indent=2)
    
    raise ValueError(f"Unknown resource URI: {uri}")


@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    """List available e-commerce tools"""
    return [
        types.Tool(
            name="search_products",
            description="Search for products by name, description, or filter by category and price range",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query for product name or description",
                    },
                    "category": {
                        "type": "string",
                        "description": "Filter by category (optional)",
                    },
                    "min_price": {
                        "type": "number",
                        "description": "Minimum price filter (optional)",
                    },
                    "max_price": {
                        "type": "number",
                        "description": "Maximum price filter (optional)",
                    },
                },
            },
        ),
        types.Tool(
            name="create_order",
            description="Create a new order for a customer with specified products and quantities",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "integer",
                        "description": "ID of the customer placing the order",
                    },
                    "items": {
                        "type": "array",
                        "description": "List of items to order",
                        "items": {
                            "type": "object",
                            "properties": {
                                "product_id": {
                                    "type": "integer",
                                    "description": "Product ID",
                                },
                                "quantity": {
                                    "type": "integer",
                                    "description": "Quantity to order",
                                },
                            },
                            "required": ["product_id", "quantity"],
                        },
                    },
                },
                "required": ["customer_id", "items"],
            },
        ),
        types.Tool(
            name="check_inventory",
            description="Check current stock levels for one or more products",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_ids": {
                        "type": "array",
                        "description": "List of product IDs to check",
                        "items": {"type": "integer"},
                    },
                },
                "required": ["product_ids"],
            },
        ),
        types.Tool(
            name="update_order_status",
            description="Update the status of an existing order",
            inputSchema={
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "integer",
                        "description": "ID of the order to update",
                    },
                    "status": {
                        "type": "string",
                        "enum": ["pending", "processing", "shipped", "delivered", "cancelled"],
                        "description": "New order status",
                    },
                },
                "required": ["order_id", "status"],
            },
        ),
        types.Tool(
            name="get_low_stock_products",
            description="Find products with stock below a specified threshold",
            inputSchema={
                "type": "object",
                "properties": {
                    "threshold": {
                        "type": "integer",
                        "description": f"Stock threshold (default: {LOW_STOCK_THRESHOLD})",
                        "default": LOW_STOCK_THRESHOLD,
                    },
                },
            },
        ),
        types.Tool(
            name="get_customer_orders",
            description="Get all orders for a specific customer",
            inputSchema={
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "integer",
                        "description": "Customer ID",
                    },
                },
                "required": ["customer_id"],
            },
        ),
        types.Tool(
            name="update_inventory",
            description="Update stock quantity for a product",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_id": {
                        "type": "integer",
                        "description": "Product ID",
                    },
                    "stock": {
                        "type": "integer",
                        "description": "New stock quantity",
                    },
                },
                "required": ["product_id", "stock"],
            },
        ),
        types.Tool(
            name="create_customer",
            description="Register a new customer",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Customer name",
                    },
                    "email": {
                        "type": "string",
                        "description": "Customer email",
                    },
                    "phone": {
                        "type": "string",
                        "description": "Customer phone (optional)",
                    },
                    "address": {
                        "type": "string",
                        "description": "Customer address",
                    },
                },
                "required": ["name", "email", "address"],
            },
        ),
    ]


@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    """Handle tool execution"""
    
    if arguments is None:
        arguments = {}
    logger.info("Tool call: %s arguments=%s", name, arguments)
    
    if name == "search_products":
        query = arguments.get("query", "")
        category = arguments.get("category")
        min_price = arguments.get("min_price")
        max_price = arguments.get("max_price")
        
        if query:
            data = await make_api_request("GET", "/search", params={"q": query})
            products = data.get("products", [])
        else:
            params = {}
            if category:
                params["category"] = category
            products = await make_api_request("GET", "/products", params=params)
        
        if min_price is not None or max_price is not None:
            filtered = []
            for p in products:
                if min_price is not None and p["price"] < min_price:
                    continue
                if max_price is not None and p["price"] > max_price:
                    continue
                filtered.append(p)
            products = filtered
        
        return [
            types.TextContent(
                type="text",
                text=json.dumps(products, indent=2),
            )
        ]
    
    elif name == "create_order":
        customer_id = arguments["customer_id"]
        items = arguments["items"]
        
        order_data = {
            "customer_id": customer_id,
            "items": items,
        }
        
        data = await make_api_request("POST", "/orders", json=order_data)
        
        return [
            types.TextContent(
                type="text",
                text=f"Order created successfully!\n\n{json.dumps(data, indent=2)}",
            )
        ]
    
    elif name == "check_inventory":
        product_ids = arguments["product_ids"]
        inventory_info = []
        
        for product_id in product_ids:
            try:
                product = await make_api_request("GET", f"/products/{product_id}")
                inventory_info.append({
                    "product_id": product["id"],
                    "name": product["name"],
                    "stock": product["stock"],
                    "price": product["price"],
                })
            except Exception as e:
                inventory_info.append({
                    "product_id": product_id,
                    "error": str(e),
                })
        
        return [
            types.TextContent(
                type="text",
                text=json.dumps(inventory_info, indent=2),
            )
        ]
    
    elif name == "update_order_status":
        order_id = arguments["order_id"]
        status = arguments["status"]
        
        data = await make_api_request(
            "PUT",
            f"/orders/{order_id}/status",
            params={"status": status},
        )
        
        return [
            types.TextContent(
                type="text",
                text=f"Order status updated!\n\n{json.dumps(data, indent=2)}",
            )
        ]
    
    elif name == "get_low_stock_products":
        threshold = arguments.get("threshold", LOW_STOCK_THRESHOLD)
        
        products = await make_api_request("GET", "/products")
        low_stock = [p for p in products if p["stock"] < threshold]
        
        return [
            types.TextContent(
                type="text",
                text=json.dumps(low_stock, indent=2),
            )
        ]
    
    elif name == "get_customer_orders":
        customer_id = arguments["customer_id"]
        
        orders = await make_api_request(
            "GET",
            "/orders",
            params={"customer_id": customer_id},
        )
        
        return [
            types.TextContent(
                type="text",
                text=json.dumps(orders, indent=2),
            )
        ]
    
    elif name == "update_inventory":
        product_id = arguments["product_id"]
        stock = arguments["stock"]
        
        data = await make_api_request(
            "PUT",
            f"/products/{product_id}/inventory",
            json={"stock": stock},
        )
        
        return [
            types.TextContent(
                type="text",
                text=f"Inventory updated!\n\n{json.dumps(data, indent=2)}",
            )
        ]
    
    elif name == "create_customer":
        customer_data = {
            "name": arguments["name"],
            "email": arguments["email"],
            "address": arguments["address"],
        }
        if "phone" in arguments:
            customer_data["phone"] = arguments["phone"]
        
        data = await make_api_request("POST", "/customers", json=customer_data)
        
        return [
            types.TextContent(
                type="text",
                text=f"Customer created successfully!\n\n{json.dumps(data, indent=2)}",
            )
        ]
    
    logger.warning("Unknown tool requested: %s", name)
    raise ValueError(f"Unknown tool: {name}")


async def main():
    """Main entry point for the MCP server"""
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="ecommerce-mcp-server",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


if __name__ == "__main__":
    asyncio.run(main())
