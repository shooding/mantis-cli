"""Thin HTTP client for the Mantis Bug Tracker REST API.

Every Mantis REST endpoint lives under ``<base_url>/api/rest``. Authentication
is done by sending the API token verbatim in the ``Authorization`` header.

Reference: https://documenter.getpostman.com/view/29959/mantis-bug-tracker-rest-api/7Lt6zkP
"""

from __future__ import annotations

from typing import Any
from urllib.parse import quote

import requests


class MantisError(Exception):
    """Raised when the Mantis API returns an error response."""

    def __init__(self, message: str, status_code: int | None = None,
                 payload: Any = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload


class MantisClient:
    """Minimal wrapper around the Mantis REST endpoints used by the CLI."""

    def __init__(self, base_url: str, token: str, timeout: float = 30.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": token,
                "Content-Type": "application/json",
                "Accept": "application/json",
            }
        )

    # -- core ---------------------------------------------------------------
    def _request(self, method: str, path: str, *, params: Any = None,
                 json: Any = None) -> Any:
        url = f"{self.base_url}/api/rest{path}"
        try:
            resp = self.session.request(
                method, url, params=params, json=json, timeout=self.timeout
            )
        except requests.RequestException as exc:  # network-level failure
            raise MantisError(f"Request to {url} failed: {exc}") from exc

        if not resp.ok:
            detail = self._error_detail(resp)
            raise MantisError(
                f"{method} {path} -> {resp.status_code} {resp.reason}: {detail}",
                status_code=resp.status_code,
                payload=detail,
            )

        if resp.status_code == 204 or not resp.content:
            return None
        try:
            return resp.json()
        except ValueError:
            return resp.text

    @staticmethod
    def _error_detail(resp: requests.Response) -> Any:
        try:
            data = resp.json()
        except ValueError:
            return resp.text.strip()
        if isinstance(data, dict):
            return data.get("message") or data
        return data

    # -- issues -------------------------------------------------------------
    def list_issues(self, *, project_id: int | None = None,
                    filter_id: str | None = None, page: int = 1,
                    page_size: int = 25, select: str | None = None) -> Any:
        params: dict[str, Any] = {"page": page, "page_size": page_size}
        if project_id is not None:
            params["project_id"] = project_id
        if filter_id is not None:
            params["filter_id"] = filter_id
        if select:
            params["select"] = select
        return self._request("GET", "/issues", params=params)

    def get_issue(self, issue_id: int, *, select: str | None = None) -> Any:
        params = {"select": select} if select else None
        return self._request("GET", f"/issues/{issue_id}", params=params)

    def create_issue(self, payload: dict[str, Any]) -> Any:
        return self._request("POST", "/issues", json=payload)

    def update_issue(self, issue_id: int, payload: dict[str, Any]) -> Any:
        return self._request("PATCH", f"/issues/{issue_id}", json=payload)

    def delete_issue(self, issue_id: int) -> Any:
        return self._request("DELETE", f"/issues/{issue_id}")

    def add_note(self, issue_id: int, text: str, *, private: bool = False) -> Any:
        payload = {
            "text": text,
            "view_state": {"name": "private" if private else "public"},
        }
        return self._request("POST", f"/issues/{issue_id}/notes", json=payload)

    def delete_note(self, issue_id: int, note_id: int) -> Any:
        return self._request("DELETE", f"/issues/{issue_id}/notes/{note_id}")

    def add_tags(self, issue_id: int, tags: list[str]) -> Any:
        payload = {"tags": [{"name": name} for name in tags]}
        return self._request("POST", f"/issues/{issue_id}/tags", json=payload)

    def monitor_issue(self, issue_id: int) -> Any:
        return self._request("POST", f"/issues/{issue_id}/monitors", json={})

    # -- projects -----------------------------------------------------------
    def list_projects(self) -> Any:
        return self._request("GET", "/projects")

    def get_project(self, project_id: int) -> Any:
        return self._request("GET", f"/projects/{project_id}")

    def create_project(self, payload: dict[str, Any]) -> Any:
        return self._request("POST", "/projects", json=payload)

    def delete_project(self, project_id: int) -> Any:
        return self._request("DELETE", f"/projects/{project_id}")

    # -- users --------------------------------------------------------------
    def get_me(self) -> Any:
        return self._request("GET", "/users/me")

    def get_user(self, user_id: int) -> Any:
        return self._request("GET", f"/users/{user_id}")

    def get_user_by_username(self, username: str) -> Any:
        return self._request("GET", f"/users/username/{quote(username)}")

    # -- config -------------------------------------------------------------
    def get_config(self, options: list[str]) -> Any:
        # Mantis expects repeated option[] params for multiple options.
        key = "option[]" if len(options) > 1 else "option"
        params = [(key, opt) for opt in options]
        return self._request("GET", "/config", params=params)
