import httpx

from app.bff_client import BffClient, BffClientError


async def test_get_linked_user_returns_user_on_200() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["X-Bot-Api-Key"] == "secret-key"
        assert request.url.path == "/api/v1/internal/bot/users/12345"
        return httpx.Response(
            200,
            json={
                "id": "user-uuid",
                "email": "user@archengine.io",
                "username": "arch_user",
                "emailVerified": True,
            },
        )

    transport = httpx.MockTransport(handler)
    async with httpx.AsyncClient(transport=transport) as http_client:
        client = BffClient(
            base_url="http://bff:8080/api/v1",
            api_key="secret-key",
            http_client=http_client,
        )
        user = await client.get_linked_user(12345)

    assert user is not None
    assert user.id == "user-uuid"
    assert user.email == "user@archengine.io"
    assert user.username == "arch_user"
    assert user.email_verified is True


async def test_get_linked_user_returns_none_on_404() -> None:
    transport = httpx.MockTransport(lambda _: httpx.Response(404))
    async with httpx.AsyncClient(transport=transport) as http_client:
        client = BffClient(
            base_url="http://bff:8080/api/v1",
            api_key="secret-key",
            http_client=http_client,
        )
        assert await client.get_linked_user(12345) is None


async def test_get_linked_user_raises_on_error_status() -> None:
    transport = httpx.MockTransport(lambda _: httpx.Response(401, text="Unauthorized"))
    async with httpx.AsyncClient(transport=transport) as http_client:
        client = BffClient(
            base_url="http://bff:8080/api/v1",
            api_key="bad-key",
            http_client=http_client,
        )
        try:
            await client.get_linked_user(12345)
        except BffClientError as exc:
            assert "401" in str(exc)
        else:
            raise AssertionError("Expected BffClientError")
