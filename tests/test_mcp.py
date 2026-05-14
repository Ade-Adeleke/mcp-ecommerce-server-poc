import json

import pytest

import server


@pytest.mark.asyncio
async def test_search_products_tool(monkeypatch):
    async def fake_request(method, endpoint, **kwargs):
        assert method == "GET"
        assert endpoint == "/search"
        assert kwargs["params"]["q"] == "laptop"
        return {"products": [{"name": "Laptop", "price": 999.99}]}

    monkeypatch.setattr(server, "make_api_request", fake_request)

    result = await server.handle_call_tool(
        "search_products",
        {"query": "laptop"},
    )

    assert len(result) == 1
    data = json.loads(result[0].text)
    assert data[0]["name"] == "Laptop"


@pytest.mark.asyncio
async def test_create_order_tool(monkeypatch):
    captured = {}

    async def fake_request(method, endpoint, **kwargs):
        captured["method"] = method
        captured["endpoint"] = endpoint
        captured["payload"] = kwargs.get("json")
        return {"id": 10, "total_amount": 100.0}

    monkeypatch.setattr(server, "make_api_request", fake_request)

    result = await server.handle_call_tool(
        "create_order",
        {
            "customer_id": 1,
            "items": [{"product_id": 1, "quantity": 2}],
        },
    )

    assert captured["method"] == "POST"
    assert captured["endpoint"] == "/orders"
    assert captured["payload"]["customer_id"] == 1
    assert captured["payload"]["items"][0]["product_id"] == 1
    assert "Order created successfully" in result[0].text


@pytest.mark.asyncio
async def test_unknown_tool(monkeypatch):
    with pytest.raises(ValueError):
        await server.handle_call_tool("nonexistent", {})
