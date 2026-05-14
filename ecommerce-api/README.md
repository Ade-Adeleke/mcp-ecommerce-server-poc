# E-commerce API

A complete RESTful API for an e-commerce platform built with FastAPI and SQLite.

## Features

- **Product Management**: CRUD operations for products with inventory tracking
- **Customer Management**: Customer registration and profile management
- **Order Processing**: Create and manage orders with automatic inventory updates
- **Search**: Full-text search across products
- **Categories**: Product categorization and filtering

## Setup

### Option 1: Docker (Recommended)

1. **Start the API with Docker Compose:**
```bash
cd ecommerce-api
docker-compose up --build
```

The API will be available at `http://localhost:8000`

2. **Stop the API:**
```bash
docker-compose down
```

### Option 2: Local Python

1. **Install dependencies:**
```bash
cd ecommerce-api
pip install -r requirements.txt
```

2. **Run the server:**
```bash
python main.py
```

The API will be available at `http://localhost:8000`

> **Note:** When using the project-level `docker-compose up`, the API is exposed on `http://localhost:8001`. Adjust the examples below accordingly.

### API Key Security

Mutating endpoints (`POST`/`PUT`) require an API key via the `X-API-Key` header. The key defaults to `supersecretkey` and can be overridden by setting the `API_KEY` environment variable.

```bash
export API_KEY=supersecretkey  # customize in production
```

All protected requests must include:

```bash
-H "X-API-Key: $API_KEY"
```

### View API Documentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Database

The API uses SQLite with automatic initialization and seed data:
- **10 sample products** across 4 categories (Electronics, Furniture, Appliances, Sports)
- **3 sample customers**
- Database file: `ecommerce.db` (created automatically)

## API Endpoints

### Products

- `GET /products` - List all products
  - Query params: `skip`, `limit`, `category`
- `GET /products/{id}` - Get product by ID
- `POST /products` - Create new product
- `PUT /products/{id}/inventory` - Update product stock

### Customers

- `GET /customers` - List all customers
- `GET /customers/{id}` - Get customer by ID
- `POST /customers` - Create new customer

### Orders

- `GET /orders` - List all orders
  - Query params: `skip`, `limit`, `customer_id`
- `GET /orders/{id}` - Get order by ID
- `POST /orders` - Create new order (automatically updates inventory)
- `PUT /orders/{id}/status` - Update order status

### Search & Categories

- `GET /search?q=query` - Search products by name or description
- `GET /categories` - List all product categories

## Example Usage

### Create an Order

```bash
curl -X POST "http://localhost:8000/orders" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $API_KEY" \
  -d '{
    "customer_id": 1,
    "items": [
      {"product_id": 1, "quantity": 2},
      {"product_id": 3, "quantity": 1}
    ]
  }'
```

### Search Products

```bash
curl "http://localhost:8000/search?q=laptop"
```

### Update Inventory

```bash
curl -X PUT "http://localhost:8000/products/1/inventory" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $API_KEY" \
  -d '{"stock": 100}'
```

## Data Models

### Product
- `id`: Integer
- `name`: String
- `description`: String
- `price`: Float
- `category`: String
- `stock`: Integer
- `created_at`: DateTime

### Customer
- `id`: Integer
- `name`: String
- `email`: String (unique)
- `phone`: String (optional)
- `address`: String
- `created_at`: DateTime

### Order
- `id`: Integer
- `customer_id`: Integer
- `status`: Enum (pending, processing, shipped, delivered, cancelled)
- `total_amount`: Float
- `items`: List of OrderItems
- `created_at`: DateTime

### OrderItem
- `id`: Integer
- `order_id`: Integer
- `product_id`: Integer
- `quantity`: Integer
- `price`: Float

## Next Steps

After testing the API, you'll build an MCP server that wraps this API, allowing AI assistants to:
- Browse products and inventory
- Search for items
- Create orders
- Check stock levels
- View order history
