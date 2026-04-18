import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app


@pytest.mark.asyncio
async def test_research_endpoint_exists():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/research",
            json={"query": "test"},
            headers={"Accept": "text/event-stream"},
        )
        # Should return 200 with SSE content type (even if agent fails without API keys)
        assert response.status_code == 200
        assert "text/event-stream" in response.headers.get("content-type", "")
