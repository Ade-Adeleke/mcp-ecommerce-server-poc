import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Ensure project packages are importable
PROJECT_ROOT = Path(__file__).resolve().parents[1]
ECOMMERCE_PATH = PROJECT_ROOT / "ecommerce-api"
MCP_PATH = PROJECT_ROOT / "mcp-server"

if str(ECOMMERCE_PATH) not in sys.path:
    sys.path.insert(0, str(ECOMMERCE_PATH))
if str(MCP_PATH) not in sys.path:
    sys.path.insert(0, str(MCP_PATH))

import main  # noqa: E402
from database import Base, DBProduct, DBCustomer  # noqa: E402
from database import get_db  # noqa: E402
from main import app  # noqa: E402
import server  # noqa: E402

TEST_API_KEY = "test-key"
os.environ.setdefault("API_KEY", TEST_API_KEY)


@pytest.fixture(autouse=True)
def set_api_key_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ensure API key is always set for protected endpoints."""
    monkeypatch.setenv("API_KEY", TEST_API_KEY)
    main.API_KEY = TEST_API_KEY


@pytest.fixture()
def app_context():
    """Provide TestClient and session factory backed by in-memory SQLite."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    yield {
        "client": client,
        "session_factory": TestingSessionLocal,
    }

    app.dependency_overrides.pop(get_db, None)
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(app_context):
    return app_context["client"]


@pytest.fixture()
def session_factory(app_context):
    return app_context["session_factory"]


@pytest.fixture()
def seed_customer_product(client, session_factory):
    """Seed database with a default customer and product."""
    with session_factory() as session:
        product = DBProduct(
            name="Laptop",
            description="High-performance laptop",
            price=999.99,
            category="Electronics",
            stock=100,
        )
        customer = DBCustomer(
            name="Jane Doe",
            email="jane@example.com",
            phone="555-0100",
            address="123 Elm St",
        )
        session.add_all([product, customer])
        session.commit()

    return client
