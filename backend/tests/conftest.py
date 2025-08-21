# Set up test environment before importing anything else
import os

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-testing-only")
os.environ.setdefault("DEBUG", "true")

# Import shared fixtures from test_fixtures.py
from tests.test_fixtures import *
