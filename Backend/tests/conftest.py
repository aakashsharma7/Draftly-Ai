"""Pytest configuration, fixtures, and shared test utilities."""

from __future__ import annotations

import asyncio
import uuid
from typing import AsyncGenerator, Generator
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from api.auth import hash_password, create_access_token
from api.config import settings
from api.main import create_app
from api.models.user import User
from db.base import Base

# ── Test DB (SQLite in-memory for speed) ──────────────────────────────────────
TEST_DB_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(TEST_DB_URL, echo=False)
TestSessionLocal = async_sessionmaker(
    bind=test_engine, class_=AsyncSession, expire_on_commit=False
)


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestSessionLocal() as session:
        yield session

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture()
def test_user() -> dict:
    return {
        "id": str(uuid.uuid4()),
        "email": "test@devmind.ai",
        "password": "TestPassword123!",
    }


@pytest.fixture()
def auth_token(test_user: dict) -> str:
    return create_access_token(test_user["id"])


@pytest.fixture()
def app():
    """FastAPI test app with overridden DB dependency."""
    from api.dependencies import get_db

    app_ = create_app()

    async def override_get_db():
        async with TestSessionLocal() as session:
            yield session

    app_.dependency_overrides[get_db] = override_get_db
    return app_


@pytest.fixture()
def client(app) -> Generator[TestClient, None, None]:
    with TestClient(app) as client:
        yield client


@pytest_asyncio.fixture()
async def async_client(app) -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


# ── Sample data fixtures ──────────────────────────────────────────────────────

SAMPLE_PYTHON_CODE = '''
import os
import subprocess

def connect_to_db(password):
    # nosec: hardcoded password for testing bandit detection
    conn_str = f"postgresql://user:hardcoded_password@localhost/db"
    return conn_str

class UserService:
    """Service for user management."""

    def __init__(self, db):
        self.db = db

    def get_user(self, user_id: int):
        query = f"SELECT * FROM users WHERE id = {user_id}"  # SQL injection
        return self.db.execute(query)
'''

SAMPLE_DIFF = '''--- a/src/service.py
+++ b/src/service.py
@@ -1,5 +1,20 @@
+import os
+import subprocess
+
+def connect_to_db(password):
+    conn_str = f"postgresql://user:hardcoded_password@localhost/db"
+    return conn_str
+
+class UserService:
+    """Service for user management."""
+
+    def __init__(self, db):
+        self.db = db
+
+    def get_user(self, user_id: int):
+        query = f"SELECT * FROM users WHERE id = {user_id}"
+        return self.db.execute(query)
+
 def existing_function():
     pass
'''
