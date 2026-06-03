"""Tests for the CLI layer (Mantis HTTP calls mocked with responses)."""

import json

import responses
from click.testing import CliRunner

from mantis_cli.cli import main

BASE = "https://mantis.example.com/api/rest"
ENV = {"MANTIS_URL": "https://mantis.example.com", "MANTIS_API_KEY": "tok"}


def run(args, **kw):
    return CliRunner().invoke(main, args, env=ENV, **kw)


def test_help_lists_groups():
    result = run(["--help"])
    assert result.exit_code == 0
    for group in ("issue", "project", "user", "config"):
        assert group in result.output


def test_missing_config_exits_2():
    result = CliRunner().invoke(main, ["user", "me"], env={
        "MANTIS_URL": "", "MANTIS_API_KEY": ""})
    assert result.exit_code == 2
    assert "not set" in result.output


@responses.activate
def test_issue_list_json_output():
    responses.add(responses.GET, f"{BASE}/issues",
                  json={"issues": [{"id": 1, "summary": "boom"}]}, status=200)
    result = run(["--json", "issue", "list"])
    assert result.exit_code == 0
    assert "boom" in result.output


@responses.activate
def test_issue_create_requires_project():
    result = run(["issue", "create", "--summary", "s", "--description", "d"])
    assert result.exit_code != 0
    assert "project" in result.output.lower()


@responses.activate
def test_issue_create_builds_payload():
    responses.add(responses.POST, f"{BASE}/issues",
                  json={"issue": {"id": 5}}, status=201)
    result = run(["issue", "create", "--summary", "s", "--description", "d",
                  "--project-id", "1", "--priority", "high"])
    assert result.exit_code == 0
    body = json.loads(responses.calls[0].request.body)
    assert body["summary"] == "s"
    assert body["project"] == {"id": 1}
    assert body["priority"] == {"name": "high"}


@responses.activate
def test_issue_delete_confirm_abort():
    result = run(["issue", "delete", "3"], input="n\n")
    assert result.exit_code != 0  # aborted, no HTTP call made
    assert len(responses.calls) == 0


@responses.activate
def test_issue_delete_with_yes():
    responses.add(responses.DELETE, f"{BASE}/issues/3", status=204)
    result = run(["issue", "delete", "3", "--yes"])
    assert result.exit_code == 0
    assert "Deleted issue 3" in result.output


@responses.activate
def test_user_get_by_username():
    responses.add(responses.GET, f"{BASE}/users/username/alice",
                  json={"users": [{"id": 2, "name": "alice"}]}, status=200)
    result = run(["user", "get", "alice"])
    assert result.exit_code == 0
    assert "alice" in result.output


@responses.activate
def test_api_error_exit_code_1():
    responses.add(responses.GET, f"{BASE}/issues/99",
                  json={"message": "boom"}, status=500)
    result = run(["issue", "get", "99"])
    assert result.exit_code == 1
    assert "boom" in result.output
