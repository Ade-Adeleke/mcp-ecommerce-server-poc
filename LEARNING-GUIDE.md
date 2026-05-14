# MCP Learning Guide: E-commerce Example

This guide walks you through understanding MCP (Model Context Protocol) by building a real e-commerce system.

## Table of Contents

1. [What is MCP?](#what-is-mcp)
2. [Project Overview](#project-overview)
3. [Step-by-Step Walkthrough](#step-by-step-walkthrough)
4. [Testing Your MCP Server](#testing-your-mcp-server)
5. [Understanding the Code](#understanding-the-code)
6. [Common Use Cases](#common-use-cases)

## What is MCP?

**Model Context Protocol (MCP)** is a standard way for AI assistants to interact with external data and tools.

### The Problem MCP Solves

**Without MCP:**
```
User: "Do you have laptops under $1000?"
AI: "I don't have access to your inventory database."
```

**With MCP:**
```
User: "Do you have laptops under $1000?"
AI: [calls search_products tool]
AI: "Yes! Found 'High-performance laptop' for $999.99 with 50 in stock."
```

### Key Concepts

1. **Resources**: Read-only data (like files or database records)
2. **Tools**: Actions the AI can perform (like creating orders)
3. **Prompts**: Pre-defined templates for common queries

## Project Overview

We've built two components:

### 1. E-commerce REST API (FastAPI)
- Traditional web API with endpoints
- SQLite database
- CRUD operations for products, orders, customers

### 2. MCP Server (Python)
- Wraps the REST API
- Exposes data as MCP resources
- Provides tools for AI to interact with the API

```
AI Assistant
     ↓
MCP Server (Bridge)
     ↓
REST API
     ↓
Database
```

## Step-by-Step Walkthrough

### Step 1: Start the E-commerce API

```bash
cd ecommerce-api
docker-compose up
```

**What's happening:**
- FastAPI server starts on port 8001
- SQLite database created with sample data
- 10 products, 3 customers loaded

**Verify:** Open http://localhost:8001/docs

### Step 2: Install MCP Server Dependencies

```bash
cd ../mcp-server
pip install -r requirements.txt
```

**What's installed:**
- `mcp`: Official MCP Python SDK
- `httpx`: Async HTTP client to call the API
- `pydantic`: Data validation

### Step 3: Understand the MCP Server Structure

Open `mcp-server/server.py` and look at the key parts:

#### A. Resources (Lines 20-50)
```python
@server.list_resources()
async def handle_list_resources():
    return [
        types.Resource(
            uri="products://all",
            name="All Products",
            ...
        )
    ]
```

**What this does:** Tells AI what data is available to read.

#### B. Reading Resources (Lines 52-90)
```python
@server.read_resource()
async def handle_read_resource(uri):
    if uri == "products://all":
        data = await make_api_request("GET", "/products")
        return json.dumps(data)
```

**What this does:** Fetches data when AI requests a resource.

#### C. Tools (Lines 92-200)
```python
@server.list_tools()
async def handle_list_tools():
    return [
        types.Tool(
            name="search_products",
            description="Search for products...",
            inputSchema={...}
        )
    ]
```

**What this does:** Defines actions AI can perform.

#### D. Tool Execution (Lines 202-400)
```python
@server.call_tool()
async def handle_call_tool(name, arguments):
    if name == "search_products":
        # Call the REST API
        data = await make_api_request("GET", "/search", ...)
        return [types.TextContent(text=json.dumps(data))]
```

**What this does:** Executes the tool when AI calls it.

### Step 4: Test with MCP Inspector

The MCP Inspector is a web UI for testing MCP servers.

```bash
# Install globally
npm install -g @modelcontextprotocol/inspector

# Run with your server
mcp-inspector python server.py
```

**Open the URL** (usually http://localhost:5173)

**Try these tests:**

1. **View Resources:**
   - Click "Resources" tab
   - See `products://all`, `categories://list`, etc.
   - Click one to view the data

2. **Call a Tool:**
   - Click "Tools" tab
   - Select `search_products`
   - Enter: `{"query": "laptop"}`
   - Click "Execute"
   - See the results!

3. **Create an Order:**
   - Select `create_order` tool
   - Enter:
     ```json
     {
       "customer_id": 1,
       "items": [
         {"product_id": 1, "quantity": 2}
       ]
     }
     ```
   - Execute and see the order created

### Step 5: Use with an AI Assistant

#### Option A: Claude Desktop

1. **Find config file:**
   - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - Windows: `%APPDATA%/Claude/claude_desktop_config.json`

2. **Add MCP server:**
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

3. **Restart Claude Desktop**

4. **Try asking:**
   - "What products do you have?"
   - "Search for headphones under $200"
   - "Create an order for customer 1 with 2 laptops"

#### Option B: Cline (VS Code)

1. Open Cline settings
2. Add MCP server configuration
3. Use natural language to interact with your e-commerce system

## Understanding the Code

### How Resources Work

```python
# 1. AI asks: "What resources are available?"
@server.list_resources()
async def handle_list_resources():
    return [types.Resource(uri="products://all", ...)]

# 2. AI requests: "Show me products://all"
@server.read_resource()
async def handle_read_resource(uri):
    if uri == "products://all":
        # Call your REST API
        data = await make_api_request("GET", "/products")
        # Return as JSON string
        return json.dumps(data)
```

### How Tools Work

```python
# 1. AI asks: "What tools can I use?"
@server.list_tools()
async def handle_list_tools():
    return [
        types.Tool(
            name="search_products",
            description="Search for products",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string"}
                }
            }
        )
    ]

# 2. AI calls: search_products(query="laptop")
@server.call_tool()
async def handle_call_tool(name, arguments):
    if name == "search_products":
        query = arguments["query"]
        # Call your REST API
        data = await make_api_request("GET", "/search", params={"q": query})
        # Return results
        return [types.TextContent(text=json.dumps(data))]
```

### The Flow

```
1. User asks AI: "Find laptops under $1000"
2. AI thinks: "I need to search products"
3. AI calls: search_products(query="laptop", max_price=1000)
4. MCP Server receives the call
5. MCP Server calls REST API: GET /search?q=laptop
6. MCP Server filters by price
7. MCP Server returns results to AI
8. AI formats response for user
```

## Common Use Cases

### Use Case 1: Customer Service Bot

**Scenario:** Customer asks about their order

**User:** "What's the status of my order #5?"

**Behind the scenes:**
1. AI calls `get_customer_orders(customer_id=X)`
2. AI finds order #5
3. AI responds with status

### Use Case 2: Inventory Management

**Scenario:** Manager wants to know low stock items

**User:** "Which products need restocking?"

**Behind the scenes:**
1. AI calls `get_low_stock_products(threshold=20)`
2. AI gets list of products with <20 units
3. AI formats as a report

### Use Case 3: Sales Assistant

**Scenario:** Customer wants product recommendations

**User:** "I need wireless headphones for running, budget $150"

**Behind the scenes:**
1. AI calls `search_products(query="headphones", max_price=150)`
2. AI filters for wireless/sports categories
3. AI recommends best matches

## Testing Your MCP Server

### Test 1: Search Products

```bash
# In MCP Inspector, call search_products:
{
  "query": "laptop",
  "max_price": 1000
}

# Expected: List of laptops under $1000
```

### Test 2: Create Order

```bash
# Call create_order:
{
  "customer_id": 1,
  "items": [
    {"product_id": 1, "quantity": 2},
    {"product_id": 3, "quantity": 1}
  ]
}

# Expected: Order created with total amount
```

### Test 3: Check Inventory

```bash
# Call check_inventory:
{
  "product_ids": [1, 2, 3]
}

# Expected: Stock levels for each product
```

### Test 4: Low Stock Alert

```bash
# Call get_low_stock_products:
{
  "threshold": 30
}

# Expected: Products with stock < 30
```

## Key Takeaways

1. **MCP is a Bridge**: It connects AI to your existing systems
2. **No API Changes**: Your REST API stays the same
3. **Standardized**: Any MCP-compatible AI can use your server
4. **Flexible**: Add new tools without changing the AI
5. **Secure**: You control what data and actions are exposed

## Next Steps

1. **Experiment**: Try different tool combinations
2. **Extend**: Add more tools (refunds, analytics, etc.)
3. **Integrate**: Connect with real AI assistants
4. **Build**: Create MCP servers for your own APIs

## Troubleshooting

**MCP server won't start:**
- Check Python version (3.11+)
- Install dependencies: `pip install -r requirements.txt`

**Can't connect to API:**
- Ensure e-commerce API is running: `docker-compose ps`
- Check API URL in `config.py`

**Tools return errors:**
- Check API is responding: `curl http://localhost:8001/products`
- Look at MCP server logs for details

## Resources

- [MCP Documentation](https://modelcontextprotocol.io)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Specification](https://spec.modelcontextprotocol.io)
- [FastAPI Docs](https://fastapi.tiangolo.com)
