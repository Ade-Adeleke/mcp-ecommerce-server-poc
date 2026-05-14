import os

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8001")

API_TIMEOUT = 30.0

LOW_STOCK_THRESHOLD = 20

API_KEY = os.getenv("API_KEY", "")
