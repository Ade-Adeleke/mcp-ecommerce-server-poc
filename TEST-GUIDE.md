# Testing Guide

Quick guide to test your MCP e-commerce setup.

## Option 1: Docker (Easiest)

### Start Everything

```bash
# From the MCP-Test directory
docker-compose up --build
```

This starts:
- E-commerce API on port 8001
- MCP Server (ready for connections)

### Test the Setup

```bash
# In a new terminal, test the MCP server
docker exec -it mcp-server python test_mcp.py
```

You should see:
```
🧪 Testing MCP Server Setup
==================================================

1️⃣ Testing API connection...
   ✅ E-commerce API is reachable
   
2️⃣ Testing API endpoints...
   ✅ Products endpoint: 10 products found
   ✅ Categories endpoint: 4 categories
   ✅ Search endpoint: Found results
   
3️⃣ MCP Server Status...
   ✅ All API endpoints are working
   ✅ MCP server is ready to use
```

### Test with MCP Inspector

```bash
# Install MCP Inspector (one-time)
npm install -g @modelcontextprotocol/inspector

# Run inspector (from host, not in Docker)
cd mcp-server
mcp-inspector python server.py
```

Open http://localhost:5173 and try:

**Test 1: View Resources**
- Click "Resources" tab
- Click `products://all` to see all products

**Test 2: Search Products**
- Click "Tools" tab
- Select `search_products`
- Input: `{"query": "laptop"}`
- Click "Execute"

**Test 3: Create Order**
- Select `create_order`
- Input:
  ```json
  {
    "customer_id": 1,
    "items": [
      {"product_id": 1, "quantity": 2}
    ]
  }
  ```
- Click "Execute"

**Test 4: Check Inventory**
- Select `check_inventory`
- Input: `{"product_ids": [1, 2, 3]}`
- Click "Execute"

## Option 2: Local Python

### Start API with Docker

```bash
cd ecommerce-api
docker-compose up
```

### Run MCP Server Locally

```bash
cd ../mcp-server
pip install -r requirements.txt
python test_mcp.py
```

### Test with MCP Inspector

```bash
mcp-inspector python server.py
```

## Option 3: Manual API Testing

Test the e-commerce API directly:

```bash
# Get all products
curl http://localhost:8001/products

# Search for laptops
curl "http://localhost:8001/search?q=laptop"

# Get categories
curl http://localhost:8001/categories

# Create an order
curl -X POST http://localhost:8001/orders \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "items": [
      {"product_id": 1, "quantity": 2}
    ]
  }'

# Check order
curl http://localhost:8001/orders/1
```

## Troubleshooting

### API not responding
```bash
# Check if containers are running
docker-compose ps

# View logs
docker-compose logs ecommerce-api

# Restart
docker-compose restart
```

### MCP server can't connect
```bash
# Test API from MCP container
docker exec -it mcp-server curl http://ecommerce-api:8000/products

# Or test from host
curl http://localhost:8001/products
```

### Port conflicts
```bash
# Change port in docker-compose.yml
ports:
  - "8002:8000"  # Use 8002 instead
```

## Integration with AI Assistants

### Claude Desktop

Edit config file:
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%/Claude/claude_desktop_config.json`

Add:
```json
{
  "mcpServers": {
    "ecommerce": {
      "command": "python",
      "args": ["/absolute/path/to/MCP-Test/mcp-server/server.py"]
    }
  }
}
```

### Cline (VS Code)

1. Open Cline settings
2. Add MCP server configuration
3. Point to `server.py`

### Test Queries

Once connected, try asking:

- "What products do you have?"
- "Search for headphones under $200"
- "Create an order for customer 1 with 2 laptops"
- "Which products are low in stock?"
- "Show me all orders for customer 2"

## Success Criteria

✅ E-commerce API responds on port 8001  
✅ MCP server can connect to API  
✅ MCP Inspector shows resources and tools  
✅ Can call tools and get results  
✅ AI assistant can interact with your e-commerce system  

## Next Steps

1. Read `LEARNING-GUIDE.md` for detailed explanations
2. Experiment with different tool combinations
3. Try integrating with Claude Desktop or Cline
4. Extend the MCP server with custom tools
