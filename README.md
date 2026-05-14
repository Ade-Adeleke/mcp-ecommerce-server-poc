# MCP E-commerce Learning Project

A complete example demonstrating how to build MCP (Model Context Protocol) servers by creating an e-commerce system with AI integration.

## 🎯 What You'll Learn

- What MCP is and when to use it
- How to build a REST API (FastAPI + SQLite)
- How to wrap an API with an MCP server
- How AI assistants interact with your data through MCP
- Real-world use cases for MCP

## 📁 Project Structure

```
MCP-Test/
├── ecommerce-api/          # FastAPI REST API
│   ├── main.py             # API endpoints
│   ├── database.py         # SQLite setup
│   ├── models.py           # Pydantic models
│   ├── Dockerfile          # Container config
│   └── docker-compose.yml  # Easy deployment
│
├── mcp-server/             # MCP Gateway
│   ├── server.py           # MCP implementation
│   ├── config.py           # Configuration
│   └── requirements.txt    # Dependencies
│
├── LEARNING-GUIDE.md       # Detailed tutorial
└── README.md               # This file
```

## 🚀 Quick Start

### 1. Start the E-commerce API

```bash
cd ecommerce-api
docker-compose up --build
```

API available at: http://localhost:8001/docs

### 2. Install MCP Server Dependencies

```bash
cd ../mcp-server
pip install -r requirements.txt
```

Set a shared API key for both services (defaults to `supersecretkey` if unset):

```bash
export API_KEY=supersecretkey
```

### 3. Test with MCP Inspector

```bash
# Install MCP Inspector (one-time)
npm install -g @modelcontextprotocol/inspector

# Run the inspector with your MCP server
mcp-inspector python server.py
```

Open http://localhost:5173 to interact with your MCP server!

## 🎓 Learning Path

### Step 1: Understand the E-commerce API

The REST API provides:
- **Products**: CRUD operations, search, inventory management
- **Orders**: Create orders, update status, view history
- **Customers**: Registration and management

**Try it:** Open http://localhost:8001/docs and test the endpoints

### Step 2: Explore the MCP Server

The MCP server exposes:

**Resources** (Read-only data):
- `products://all` - All products
- `categories://list` - Product categories
- `orders://recent` - Recent orders
- `customers://all` - Customer list

**Tools** (Actions AI can perform):
- `search_products` - Search with filters
- `create_order` - Place new orders
- `check_inventory` - Get stock levels
- `update_order_status` - Change order status
- `get_low_stock_products` - Find items needing restock
- `create_customer` - Register customers
- `update_inventory` - Adjust stock

### Step 3: Test with MCP Inspector

1. Run: `mcp-inspector python server.py`
2. Open the web UI
3. Try calling tools:
   - Search for products
   - Create an order
   - Check inventory

### Step 4: Integrate with AI

Configure with Claude Desktop, Cline, or other MCP clients.

**Example config for Claude Desktop:**
```json
{
  "mcpServers": {
    "ecommerce": {
      "command": "python",
      "args": ["/absolute/path/to/mcp-server/server.py"]
    }
  }
}
```

## 💡 Example Use Cases

### Customer Service Bot
```
User: "What's the status of order #5?"
AI: [calls appropriate tools]
AI: "Order #5 is currently 'shipped' and contains 2 laptops..."
```

### Inventory Management
```
User: "Which products are low in stock?"
AI: [calls get_low_stock_products]
AI: "3 products are below threshold: Desk Chair (15 units)..."
```

### Sales Assistant
```
User: "Find me wireless headphones under $200"
AI: [calls search_products with filters]
AI: "Found 2 options: Noise-cancelling headphones ($199.99)..."
```

## 🏗️ Architecture

```
┌─────────────────────┐
│   AI Assistant      │  Natural language queries
│  (Claude, etc.)     │
└──────────┬──────────┘
           │ MCP Protocol
           │
┌──────────▼──────────┐
│    MCP Server       │  Translates AI requests
│   (Python/stdio)    │  to API calls
└──────────┬──────────┘
           │ HTTP/REST
           │
┌──────────▼──────────┐
│  E-commerce API     │  Business logic
│    (FastAPI)        │
└──────────┬──────────┘
           │
┌──────────▼──────────┐
│   SQLite Database   │  Data storage
└─────────────────────┘
```

## 📚 Documentation

- **[LEARNING-GUIDE.md](LEARNING-GUIDE.md)** - Comprehensive tutorial with code explanations
- **[ecommerce-api/README.md](ecommerce-api/README.md)** - API documentation
- **[mcp-server/README.md](mcp-server/README.md)** - MCP server setup and usage

## 🧪 Testing

### Test the REST API

```bash
# Get all products
curl http://localhost:8001/products

# Search products
curl "http://localhost:8001/search?q=laptop"

# Create an order
curl -X POST http://localhost:8001/orders \
  -H "Content-Type: application/json" \
  -d '{"customer_id": 1, "items": [{"product_id": 1, "quantity": 2}]}'
```

### Test the MCP Server

Use MCP Inspector (recommended) or integrate with an MCP client. Protected endpoints require the `X-API-Key` header.

## 🔧 Configuration

### E-commerce API
- Port: 8001 (configurable in `docker-compose.yml`)
- Database: SQLite (`ecommerce.db`)
- Seed data: 10 products, 3 customers
- Security: Mutating endpoints require `X-API-Key`

### MCP Server
- Edit `mcp-server/config.py`:
  ```python
  API_BASE_URL = "http://localhost:8001"
  LOW_STOCK_THRESHOLD = 20
  ```
- The server automatically forwards the `API_KEY` header when set

## 🧾 Logging

- FastAPI logs every request plus key events (order creation, inventory updates)
- The MCP server logs each tool invocation and upstream HTTP call
- Inspect logs locally via the console or with Docker:
  ```bash
  docker-compose logs -f ecommerce-api mcp-server
  ```

## 🎯 Key Concepts

### What is MCP?
Model Context Protocol is a standard for connecting AI assistants to external data and tools.

### When to Use MCP?
- AI needs access to live data (databases, APIs)
- You want AI to perform actions (create orders, update records)
- You need a standardized interface for multiple AI applications
- You want to control what AI can access

### MCP vs Direct API Access
- **MCP**: Standardized, works with any MCP client, declarative
- **Direct API**: Custom integration for each AI, imperative

## 🛠️ Extending the Project

Ideas for enhancement:
1. Add authentication/authorization
2. Implement webhooks for order updates
3. Add analytics tools (sales reports, trends)
4. Create prompts for common queries
5. Add product recommendations
6. Implement refund/return processing

## 📖 Resources

- [MCP Documentation](https://modelcontextprotocol.io)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Specification](https://spec.modelcontextprotocol.io)
- [FastAPI Documentation](https://fastapi.tiangolo.com)

## 🐛 Troubleshooting

**Port 8001 already in use:**
- Change port in `docker-compose.yml`
- Or stop the conflicting process

**MCP server can't connect to API:**
- Ensure API is running: `docker-compose ps`
- Check `config.py` has correct URL

**Module not found errors:**
- Install dependencies: `pip install -r requirements.txt`

## 📝 License

This is a learning project - feel free to use and modify as needed!

## 🤝 Contributing

This is a tutorial project, but suggestions for improvements are welcome!

---

**Ready to learn MCP?** Start with the [LEARNING-GUIDE.md](LEARNING-GUIDE.md)!
