# E-commerce MCP Server

An MCP (Model Context Protocol) server that provides AI assistants with access to your e-commerce API.

## What This Does

This MCP server acts as a bridge between AI assistants and your e-commerce REST API, allowing AI to:
- Browse products and inventory
- Search for items
- Create and manage orders
- Check stock levels
- Manage customers

## Prerequisites

1. **E-commerce API must be running**
   ```bash
   cd ../ecommerce-api
   docker-compose up
   ```
   The API should be accessible at `http://localhost:8001`

2. **API Key configured**
   ```bash
   export API_KEY=supersecretkey  # must match the FastAPI service
   ```

3. **Python 3.11+** installed

## Setup

1. **Install dependencies:**
   ```bash
   cd mcp-server
   pip install -r requirements.txt
   ```

2. **Configure environment (optional):**
   Update variables in `config.py` or export environment variables:
   ```bash
   export API_BASE_URL=http://localhost:8001
   export API_KEY=supersecretkey
   ```

## Running the MCP Server

### Option 1: Direct Execution (for testing)

```bash
python server.py
```

The server runs on stdio and waits for MCP client connections.

### Option 2: Configure with MCP Client

Add to your MCP client configuration (e.g., Claude Desktop, Cline, etc.):

```json
{
  "mcpServers": {
    "ecommerce": {
      "command": "python",
      "args": ["/Users/king/MCP-Test/mcp-server/server.py"]
    }
  }
}
```

Ensure the MCP client inherits the `API_KEY` environment variable so authenticated requests succeed.

For **Claude Desktop**, edit:
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%/Claude/claude_desktop_config.json`

For **Cline** (VS Code extension):
- Open Cline settings
- Add MCP server configuration

## Available Resources

Resources are read-only data that AI can browse:

- **`products://all`** - Complete product catalog
- **`categories://list`** - All product categories
- **`orders://recent`** - Recent orders (last 50)
- **`customers://all`** - Customer directory
- **`products://{id}`** - Specific product details
- **`orders://{id}`** - Specific order details

## Available Tools

Tools are actions AI can perform:

### 1. `search_products`
Search for products by name, category, or price range.

**Parameters:**
- `query` (string, optional): Search term
- `category` (string, optional): Filter by category
- `min_price` (number, optional): Minimum price
- `max_price` (number, optional): Maximum price

**Example:**
```json
{
  "query": "laptop",
  "max_price": 1000
}
```

### 2. `create_order`
Create a new order for a customer.

**Parameters:**
- `customer_id` (integer): Customer ID
- `items` (array): List of products and quantities
  - `product_id` (integer): Product ID
  - `quantity` (integer): Quantity to order

**Example:**
```json
{
  "customer_id": 1,
  "items": [
    {"product_id": 1, "quantity": 2},
    {"product_id": 3, "quantity": 1}
  ]
}
```

### 3. `check_inventory`
Check stock levels for products.

**Parameters:**
- `product_ids` (array): List of product IDs

**Example:**
```json
{
  "product_ids": [1, 2, 3]
}
```

### 4. `update_order_status`
Update order status.

**Parameters:**
- `order_id` (integer): Order ID
- `status` (string): New status (pending, processing, shipped, delivered, cancelled)

### 5. `get_low_stock_products`
Find products below stock threshold.

**Parameters:**
- `threshold` (integer, optional): Stock threshold (default: 20)

### 6. `get_customer_orders`
Get all orders for a customer.

**Parameters:**
- `customer_id` (integer): Customer ID

### 7. `update_inventory`
Update product stock quantity.

**Parameters:**
- `product_id` (integer): Product ID
- `stock` (integer): New stock quantity

### 8. `create_customer`
Register a new customer.

**Parameters:**
- `name` (string): Customer name
- `email` (string): Customer email
- `phone` (string, optional): Phone number
- `address` (string): Customer address

## Example AI Interactions

Once configured with an MCP client, you can ask:

**"What laptops do you have under $1000?"**
- AI uses `search_products` tool with query="laptop" and max_price=1000

**"Create an order for customer 1: 2 laptops and 1 headphones"**
- AI uses `create_order` tool with appropriate parameters

**"Which products are low in stock?"**
- AI uses `get_low_stock_products` tool

**"Show me all orders for customer 2"**
- AI uses `get_customer_orders` tool

## Testing the MCP Server

### Using MCP Inspector (Recommended)

1. **Install MCP Inspector:**
   ```bash
   npm install -g @modelcontextprotocol/inspector
   ```

2. **Run the inspector:**
   ```bash
   mcp-inspector python server.py
   ```

3. **Open in browser:**
   The inspector will provide a URL (usually `http://localhost:5173`)

4. **Test tools and resources:**
   - View available resources
   - Call tools with different parameters
   - See request/response data

### Manual Testing with Python

Create a test script to call the MCP server programmatically (advanced).

## Architecture

```
┌─────────────────┐
│   AI Assistant  │
│ (Claude, etc.)  │
└────────┬────────┘
         │ MCP Protocol
         │
┌────────▼────────┐
│   MCP Server    │
│  (this code)    │
└────────┬────────┘
         │ HTTP/REST
         │
┌────────▼────────┐
│ E-commerce API  │
│   (FastAPI)     │
└────────┬────────┘
         │
┌────────▼────────┐
│  SQLite DB      │
└─────────────────┘
```

## Configuration

Edit `config.py` to customize:

```python
API_BASE_URL = "http://localhost:8001"  # E-commerce API URL
API_TIMEOUT = 30.0                       # Request timeout
LOW_STOCK_THRESHOLD = 20                 # Low stock alert threshold
```

## Troubleshooting

**"Connection refused" errors:**
- Make sure the e-commerce API is running on port 8001
- Check `docker-compose ps` in the ecommerce-api directory

**"Module not found" errors:**
- Install dependencies: `pip install -r requirements.txt`

**MCP client can't find the server:**
- Use absolute paths in MCP client configuration
- Check Python is in your PATH

## Logging

- FastAPI logs requests and protected mutations to `stdout`
- The MCP server logs each tool invocation and upstream API call
- When running under Docker, view logs with `docker-compose logs -f`

## Next Steps

1. **Test with MCP Inspector** to see how tools work
2. **Configure with Claude Desktop** or another MCP client
3. **Try natural language queries** to interact with your e-commerce system
4. **Extend the server** with more tools and resources as needed

## Learning Resources

- [MCP Documentation](https://modelcontextprotocol.io)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Specification](https://spec.modelcontextprotocol.io)
