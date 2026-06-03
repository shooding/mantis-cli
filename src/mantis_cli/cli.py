"""Command line interface for the Mantis Bug Tracker REST API."""

from __future__ import annotations

from typing import Any

import click

from . import __version__
from .client import MantisClient, MantisError
from .config import ConfigError, load_config
from .output import emit_json, emit_table


class ConfigClickError(click.ClickException):
    """A configuration error; exits with the conventional usage code 2."""

    exit_code = 2


class MantisGroup(click.Group):
    """Group that turns Mantis API errors into clean click errors."""

    def invoke(self, ctx: click.Context) -> Any:
        try:
            return super().invoke(ctx)
        except MantisError as exc:
            raise click.ClickException(str(exc)) from exc


def _client(ctx: click.Context) -> MantisClient:
    try:
        cfg = load_config(url=ctx.obj["url"], token=ctx.obj["token"])
    except ConfigError as exc:
        raise ConfigClickError(str(exc)) from exc
    return MantisClient(cfg.url, cfg.token)


def _show(ctx: click.Context, data: Any, columns: list[str] | None = None,
          title: str | None = None) -> None:
    """Render ``data`` honouring the global --json flag."""
    if ctx.obj["json"] or not columns:
        emit_json(data)
        return
    rows = data if isinstance(data, list) else [data]
    emit_table(rows, columns, title=title)


def _drop_none(payload: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in payload.items() if v is not None}


@click.group(cls=MantisGroup,
             context_settings={"help_option_names": ["-h", "--help"]})
@click.version_option(__version__, prog_name="mantis")
@click.option("--url", envvar="MANTIS_URL", help="Mantis base URL "
              "[env: MANTIS_URL].")
@click.option("--token", envvar="MANTIS_API_KEY", help="API token "
              "[env: MANTIS_API_KEY].")
@click.option("--json", "as_json", is_flag=True,
              help="Output raw JSON instead of tables.")
@click.pass_context
def main(ctx: click.Context, url: str | None, token: str | None,
         as_json: bool) -> None:
    """Command line client for the Mantis Bug Tracker REST API."""
    ctx.ensure_object(dict)
    ctx.obj["json"] = as_json
    ctx.obj["url"] = url
    ctx.obj["token"] = token


# --- issue -----------------------------------------------------------------
@main.group()
def issue() -> None:
    """Work with issues."""


@issue.command("list")
@click.option("--project-id", type=int, help="Limit to a project.")
@click.option("--filter", "filter_id", help="Named filter or filter id "
              "(e.g. assigned, reported, monitored, unassigned).")
@click.option("--page", type=int, default=1, show_default=True)
@click.option("--page-size", type=int, default=25, show_default=True)
@click.option("--select", help="Comma-separated fields to return.")
@click.pass_context
def issue_list(ctx: click.Context, project_id: int | None, filter_id: str | None,
               page: int, page_size: int, select: str | None) -> None:
    """List issues."""
    data = _client(ctx).list_issues(
        project_id=project_id, filter_id=filter_id, page=page,
        page_size=page_size, select=select,
    )
    issues = data.get("issues", []) if isinstance(data, dict) else data
    _show(ctx, issues or [],
          columns=["id", "summary", "status", "priority", "handler"],
          title="Issues")


@issue.command("get")
@click.argument("issue_id", type=int)
@click.option("--select", help="Comma-separated fields to return.")
@click.pass_context
def issue_get(ctx: click.Context, issue_id: int, select: str | None) -> None:
    """Show a single issue."""
    data = _client(ctx).get_issue(issue_id, select=select)
    emit_json(data)


@issue.command("create")
@click.option("--summary", required=True, help="Issue summary (title).")
@click.option("--description", required=True, help="Issue description.")
@click.option("--project-id", type=int, help="Project id.")
@click.option("--project-name", help="Project name (if id not given).")
@click.option("--category", default="General", show_default=True)
@click.option("--priority", help="Priority name, e.g. normal/high.")
@click.option("--severity", help="Severity name, e.g. minor/major.")
@click.option("--handler", help="Username to assign the issue to.")
@click.pass_context
def issue_create(ctx: click.Context, summary: str, description: str,
                 project_id: int | None, project_name: str | None,
                 category: str, priority: str | None, severity: str | None,
                 handler: str | None) -> None:
    """Create a new issue."""
    if project_id is None and not project_name:
        raise click.UsageError("Provide --project-id or --project-name.")
    project = _drop_none({"id": project_id, "name": project_name})
    payload = _drop_none({
        "summary": summary,
        "description": description,
        "project": project,
        "category": {"name": category},
        "priority": {"name": priority} if priority else None,
        "severity": {"name": severity} if severity else None,
        "handler": {"name": handler} if handler else None,
    })
    data = _client(ctx).create_issue(payload)
    emit_json(data)


@issue.command("update")
@click.argument("issue_id", type=int)
@click.option("--summary")
@click.option("--description")
@click.option("--status", help="Status name, e.g. assigned/resolved/closed.")
@click.option("--handler", help="Username to (re)assign to.")
@click.option("--priority")
@click.option("--severity")
@click.pass_context
def issue_update(ctx: click.Context, issue_id: int, summary: str | None,
                 description: str | None, status: str | None,
                 handler: str | None, priority: str | None,
                 severity: str | None) -> None:
    """Update fields on an issue."""
    payload = _drop_none({
        "summary": summary,
        "description": description,
        "status": {"name": status} if status else None,
        "handler": {"name": handler} if handler else None,
        "priority": {"name": priority} if priority else None,
        "severity": {"name": severity} if severity else None,
    })
    if not payload:
        raise click.UsageError("Nothing to update; pass at least one field.")
    data = _client(ctx).update_issue(issue_id, payload)
    emit_json(data)


@issue.command("delete")
@click.argument("issue_id", type=int)
@click.option("--yes", is_flag=True, help="Skip the confirmation prompt.")
@click.pass_context
def issue_delete(ctx: click.Context, issue_id: int, yes: bool) -> None:
    """Delete an issue."""
    if not yes:
        click.confirm(f"Delete issue {issue_id}?", abort=True)
    _client(ctx).delete_issue(issue_id)
    click.echo(f"Deleted issue {issue_id}.")


@issue.command("note-add")
@click.argument("issue_id", type=int)
@click.option("--text", required=True, help="Note body.")
@click.option("--private", is_flag=True, help="Make the note private.")
@click.pass_context
def issue_note_add(ctx: click.Context, issue_id: int, text: str,
                   private: bool) -> None:
    """Add a note to an issue."""
    data = _client(ctx).add_note(issue_id, text, private=private)
    emit_json(data)


@issue.command("note-delete")
@click.argument("issue_id", type=int)
@click.argument("note_id", type=int)
@click.pass_context
def issue_note_delete(ctx: click.Context, issue_id: int, note_id: int) -> None:
    """Delete a note from an issue."""
    _client(ctx).delete_note(issue_id, note_id)
    click.echo(f"Deleted note {note_id} from issue {issue_id}.")


@issue.command("tag-add")
@click.argument("issue_id", type=int)
@click.option("--tag", "tags", multiple=True, required=True,
              help="Tag name (repeatable).")
@click.pass_context
def issue_tag_add(ctx: click.Context, issue_id: int, tags: tuple[str, ...]) -> None:
    """Attach one or more tags to an issue."""
    data = _client(ctx).add_tags(issue_id, list(tags))
    emit_json(data)


@issue.command("monitor")
@click.argument("issue_id", type=int)
@click.pass_context
def issue_monitor(ctx: click.Context, issue_id: int) -> None:
    """Start monitoring an issue (as the authenticated user)."""
    data = _client(ctx).monitor_issue(issue_id)
    emit_json(data)


# --- project ---------------------------------------------------------------
@main.group()
def project() -> None:
    """Work with projects."""


@project.command("list")
@click.pass_context
def project_list(ctx: click.Context) -> None:
    """List projects."""
    data = _client(ctx).list_projects()
    projects = data.get("projects", []) if isinstance(data, dict) else data
    _show(ctx, projects or [],
          columns=["id", "name", "status", "enabled"], title="Projects")


@project.command("get")
@click.argument("project_id", type=int)
@click.pass_context
def project_get(ctx: click.Context, project_id: int) -> None:
    """Show a single project."""
    emit_json(_client(ctx).get_project(project_id))


@project.command("create")
@click.option("--name", required=True)
@click.option("--description", default="", show_default=True)
@click.option("--status", default="development", show_default=True)
@click.option("--private", is_flag=True, help="Make the project private.")
@click.pass_context
def project_create(ctx: click.Context, name: str, description: str,
                   status: str, private: bool) -> None:
    """Create a new project."""
    payload = {
        "name": name,
        "description": description,
        "status": {"name": status},
        "view_state": {"name": "private" if private else "public"},
        "enabled": True,
    }
    emit_json(_client(ctx).create_project(payload))


@project.command("delete")
@click.argument("project_id", type=int)
@click.option("--yes", is_flag=True, help="Skip the confirmation prompt.")
@click.pass_context
def project_delete(ctx: click.Context, project_id: int, yes: bool) -> None:
    """Delete a project."""
    if not yes:
        click.confirm(f"Delete project {project_id}?", abort=True)
    _client(ctx).delete_project(project_id)
    click.echo(f"Deleted project {project_id}.")


# --- user ------------------------------------------------------------------
@main.group()
def user() -> None:
    """Work with users."""


@user.command("me")
@click.pass_context
def user_me(ctx: click.Context) -> None:
    """Show the authenticated user."""
    emit_json(_client(ctx).get_me())


@user.command("get")
@click.argument("identifier")
@click.pass_context
def user_get(ctx: click.Context, identifier: str) -> None:
    """Show a user by numeric id or username."""
    client = _client(ctx)
    if identifier.isdigit():
        emit_json(client.get_user(int(identifier)))
    else:
        emit_json(client.get_user_by_username(identifier))


# --- config ----------------------------------------------------------------
@main.command("config")
@click.argument("options", nargs=-1, required=True)
@click.pass_context
def config_get(ctx: click.Context, options: tuple[str, ...]) -> None:
    """Read one or more server configuration OPTIONS."""
    emit_json(_client(ctx).get_config(list(options)))


def run() -> None:
    """Console-script entry point."""
    main()


if __name__ == "__main__":
    run()
