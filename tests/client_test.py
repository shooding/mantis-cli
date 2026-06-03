"""Tests for the MantisClient HTTP wrapper (network mocked with responses)."""

import pytest
import responses

from mantis_cli.client import MantisError

BASE = "https://mantis.example.com/api/rest"


@responses.activate
def test_auth_header_sent(client):
    responses.add(responses.GET, f"{BASE}/users/me", json={"id": 1}, status=200)
    client.get_me()
    assert responses.calls[0].request.headers["Authorization"] == "test-token"


@responses.activate
def test_list_issues_passes_params(client):
    responses.add(responses.GET, f"{BASE}/issues",
                  json={"issues": [{"id": 1}]}, status=200)
    client.list_issues(project_id=3, filter_id="assigned", page=2, page_size=10)
    qs = responses.calls[0].request.url
    assert "project_id=3" in qs
    assert "filter_id=assigned" in qs
    assert "page=2" in qs
    assert "page_size=10" in qs


@responses.activate
def test_create_issue_posts_payload(client):
    responses.add(responses.POST, f"{BASE}/issues",
                  json={"issue": {"id": 42}}, status=201)
    payload = {"summary": "s", "description": "d", "project": {"id": 1}}
    result = client.create_issue(payload)
    assert result["issue"]["id"] == 42
    import json
    assert json.loads(responses.calls[0].request.body) == payload


@responses.activate
def test_add_note_builds_view_state(client):
    responses.add(responses.POST, f"{BASE}/issues/7/notes", json={}, status=201)
    client.add_note(7, "hello", private=True)
    import json
    body = json.loads(responses.calls[0].request.body)
    assert body == {"text": "hello", "view_state": {"name": "private"}}


@responses.activate
def test_get_config_multiple_options_uses_array_param(client):
    responses.add(responses.GET, f"{BASE}/config",
                  json={"configs": []}, status=200)
    client.get_config(["a", "b"])
    url = responses.calls[0].request.url
    assert "option%5B%5D=a" in url and "option%5B%5D=b" in url


@responses.activate
def test_delete_returns_none_on_204(client):
    responses.add(responses.DELETE, f"{BASE}/issues/9", status=204)
    assert client.delete_issue(9) is None


@responses.activate
def test_error_response_raises_with_message(client):
    responses.add(responses.GET, f"{BASE}/issues/1",
                  json={"message": "not found"}, status=404)
    with pytest.raises(MantisError) as exc:
        client.get_issue(1)
    assert exc.value.status_code == 404
    assert "not found" in str(exc.value)
