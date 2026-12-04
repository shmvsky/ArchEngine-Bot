from dataclasses import dataclass

import httpx


class BffClientError(Exception):
    """Raised when BFF returns an unexpected response or cannot be reached."""


@dataclass(frozen=True, slots=True)
class LinkedUser:
    """Linked ArchEngine user returned by BFF internal bot API."""

    id: str
    email: str
    username: str | None = None
    email_verified: bool = False


class BffClient:
    """HTTP client for BFF internal bot endpoints."""

    def __init__(
        self,
        base_url: str,
        api_key: str,
        http_client: httpx.AsyncClient | None = None,
        timeout_seconds: float = 5.0,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key
        self._owns_client = http_client is None
        self._client = http_client or httpx.AsyncClient(timeout=timeout_seconds)

    async def get_linked_user(self, telegram_id: int) -> LinkedUser | None:
        """Fetch ArchEngine profile linked to `telegram_id`, or `None` if unlinked."""
        url = f"{self._base_url}/internal/bot/users/{telegram_id}"
        try:
            response = await self._client.get(
                url,
                headers={"X-Bot-Api-Key": self._api_key},
            )
        except httpx.HTTPError as exc:
            raise BffClientError(f"Failed to contact BFF: {exc}") from exc

        if response.status_code == 404:
            return None

        if response.status_code != 200:
            raise BffClientError(
                f"Unexpected BFF status {response.status_code}: {response.text}"
            )

        data = response.json()
        return LinkedUser(
            id=str(data["id"]),
            email=str(data["email"]),
            username=data.get("username"),
            email_verified=bool(data.get("emailVerified", False)),
        )

    async def close(self) -> None:
        if self._owns_client:
            await self._client.aclose()
