"""
Tests for JitsiBot Platform API
Run with: pytest
"""
import pytest
import asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from api.main import app
from api.database import get_db
from api.models import Base

# Test database URL (use in-memory SQLite for tests)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

# Create test engine
test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionLocal = sessionmaker(
    test_engine, class_=AsyncSession, expire_on_commit=False
)


async def override_get_db():
    """Override database dependency for tests"""
    async with TestSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function", autouse=True)
async def setup_database():
    """Setup test database before each test"""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_root():
    """Test API root endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "JitsiBot Platform API"
        assert data["status"] == "running"


@pytest.mark.asyncio
async def test_health_check():
    """Test health check endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_create_persona():
    """Test creating a new persona"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post("/api/personas", json={
            "name": "Test Bot",
            "description": "Test description",
            "system_prompt": "You are a test bot",
            "voice_id": "test123",
            "language": "en-US",
            "temperature": 0.5
        })
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Bot"
        assert data["id"] is not None


@pytest.mark.asyncio
async def test_list_personas():
    """Test listing personas"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Create a persona first
        await client.post("/api/personas", json={
            "name": "Test Bot 1",
            "system_prompt": "Test",
            "voice_id": "test"
        })

        # List personas
        response = await client.get("/api/personas")
        assert response.status_code == 200
        personas = response.json()
        assert len(personas) >= 1
        assert personas[0]["name"] == "Test Bot 1"


@pytest.mark.asyncio
async def test_get_persona():
    """Test getting a specific persona"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Create persona
        create_response = await client.post("/api/personas", json={
            "name": "Test Bot",
            "system_prompt": "Test",
            "voice_id": "test"
        })
        persona_id = create_response.json()["id"]

        # Get persona
        response = await client.get(f"/api/personas/{persona_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == persona_id
        assert data["name"] == "Test Bot"


@pytest.mark.asyncio
async def test_update_persona():
    """Test updating a persona"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Create persona
        create_response = await client.post("/api/personas", json={
            "name": "Test Bot",
            "system_prompt": "Test",
            "voice_id": "test"
        })
        persona_id = create_response.json()["id"]

        # Update persona
        response = await client.put(f"/api/personas/{persona_id}", json={
            "temperature": 0.9
        })
        assert response.status_code == 200
        data = response.json()
        assert data["temperature"] == 0.9


@pytest.mark.asyncio
async def test_delete_persona():
    """Test deleting a persona"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Create persona
        create_response = await client.post("/api/personas", json={
            "name": "Test Bot",
            "system_prompt": "Test",
            "voice_id": "test"
        })
        persona_id = create_response.json()["id"]

        # Delete persona
        response = await client.delete(f"/api/personas/{persona_id}")
        assert response.status_code == 200

        # Verify deleted
        get_response = await client.get(f"/api/personas/{persona_id}")
        assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_metrics():
    """Test dashboard metrics endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/api/metrics")
        assert response.status_code == 200
        data = response.json()
        assert "total_personas" in data
        assert "total_rooms" in data
        assert "active_bots" in data
        assert "total_conversations" in data
