"""REST API clients for demo API testing."""

from __future__ import annotations

from typing import Any

import requests

from config.settings import settings


class JsonPlaceholderClient:
    """Client for JSONPlaceholder — free, no-auth REST API for testing."""

    def __init__(self, base_url: str | None = None, timeout: int = 10) -> None:
        self.base_url = (base_url or settings.api_base_url).rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})

    def get_posts(self) -> requests.Response:
        return self.session.get(f"{self.base_url}/posts", timeout=self.timeout)

    def get_post(self, post_id: int) -> requests.Response:
        return self.session.get(
            f"{self.base_url}/posts/{post_id}",
            timeout=self.timeout,
        )

    def create_post(self, payload: dict[str, Any]) -> requests.Response:
        return self.session.post(
            f"{self.base_url}/posts",
            json=payload,
            timeout=self.timeout,
        )

    def update_post(self, post_id: int, payload: dict[str, Any]) -> requests.Response:
        return self.session.put(
            f"{self.base_url}/posts/{post_id}",
            json=payload,
            timeout=self.timeout,
        )

    def delete_post(self, post_id: int) -> requests.Response:
        return self.session.delete(
            f"{self.base_url}/posts/{post_id}",
            timeout=self.timeout,
        )

    def get_posts_with_auth_header(self, token: str) -> requests.Response:
        """Demonstrates authorized request pattern with Bearer token."""
        return self.session.get(
            f"{self.base_url}/posts",
            headers={"Authorization": f"Bearer {token}"},
            timeout=self.timeout,
        )


class ReqResClient:
    """Client for ReqRes API — requires x-api-key since 2025."""

    REQRES_URL = "https://reqres.in/api"

    def __init__(self, api_key: str | None = None, timeout: int = 10) -> None:
        self.base_url = self.REQRES_URL
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
        if api_key:
            self.session.headers["x-api-key"] = api_key

    def get_users(self, page: int = 1) -> requests.Response:
        return self.session.get(
            f"{self.base_url}/users",
            params={"page": page},
            timeout=self.timeout,
        )

    def login(self, email: str, password: str) -> requests.Response:
        return self.session.post(
            f"{self.base_url}/login",
            json={"email": email, "password": password},
            timeout=self.timeout,
        )


# Backward-compatible alias used by fixtures
ApiClient = JsonPlaceholderClient