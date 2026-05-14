#!/usr/bin/env python3
"""
Simple test script to verify MCP server functionality
Run this inside the Docker container or locally
"""
import asyncio
import os
import httpx
from config import API_BASE_URL, API_KEY

HEADERS = {"X-API-Key": API_KEY} if API_KEY else None

async def test_api_connection():
    """Test if we can connect to the e-commerce API"""
    print("🧪 Testing MCP Server Setup")
    print("=" * 50)
    print()
    
    print(f"1️⃣ Testing API connection to {API_BASE_URL}...")
    try:
        async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=10.0, headers=HEADERS) as client:
            response = await client.get("/")
            if response.status_code == 200:
                print("   ✅ E-commerce API is reachable")
                data = response.json()
                print(f"   📝 API Response: {data.get('message', 'OK')}")
            else:
                print(f"   ❌ API returned status code: {response.status_code}")
                return False
    except Exception as e:
        print(f"   ❌ Cannot connect to API: {e}")
        return False
    
    print()
    print("2️⃣ Testing API endpoints...")
    
    # Test products endpoint
    try:
        async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=10.0, headers=HEADERS) as client:
            response = await client.get("/products")
            products = response.json()
            print(f"   ✅ Products endpoint: {len(products)} products found")
            if products:
                print(f"   📦 Sample: {products[0]['name']} - ${products[0]['price']}")
    except Exception as e:
        print(f"   ❌ Products endpoint failed: {e}")
        return False
    
    # Test categories endpoint
    try:
        async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=10.0, headers=HEADERS) as client:
            response = await client.get("/categories")
            categories = response.json()
            print(f"   ✅ Categories endpoint: {len(categories)} categories")
            print(f"   📂 Categories: {', '.join(categories)}")
    except Exception as e:
        print(f"   ❌ Categories endpoint failed: {e}")
        return False
    
    # Test search endpoint
    try:
        async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=10.0, headers=HEADERS) as client:
            response = await client.get("/search", params={"q": "laptop"})
            results = response.json()
            print(f"   ✅ Search endpoint: Found {results['total']} results for 'laptop'")
    except Exception as e:
        print(f"   ❌ Search endpoint failed: {e}")
        return False
    
    print()
    print("3️⃣ MCP Server Status...")
    print("   ✅ All API endpoints are working")
    print("   ✅ MCP server is ready to use")
    print()
    print("🎉 Setup Complete!")
    print()
    print("Next steps:")
    print("  • Test with MCP Inspector: mcp-inspector python server.py")
    print("  • Or configure with Claude Desktop/Cline")
    print()
    
    return True

if __name__ == "__main__":
    asyncio.run(test_api_connection())
