---
name: mantis
description: Query and manage a Mantis Bug Tracker (MantisBT / MantisHub) instance from the terminal using the `mantis` command provided by the mantishub-cli package — list/get/create/update/delete issues, add notes and tags, monitor issues, manage projects, look up users, and read server config. Use whenever the user wants to interact with Mantis / MantisBT / MantisHub bug tracking, triage bugs, file or update tickets, or inspect projects from the command line.
---

# Mantis Bug Tracker CLI

The `mantis` command (from the `mantishub-cli` PyPI package) is a thin client
over the Mantis Bug Tracker REST API. Use it to triage and manage issues,
projects, and users without leaving the terminal.

## Prerequisites

1. Install the CLI (once): `pip install mantishub-cli`
2. Configure credentials. The command needs two values, read from CLI flags,
   environment variables, or a local `.env` file (in that precedence order):
   - `MANTIS_URL` — base URL, e.g. `https://your-instance.mantishub.io`
   - `MANTIS_API_KEY` — API token (Mantis: *My Account → API Tokens*)

   Verify connectivity before doing real work:

   ```bash
   mantis user me
   ```

   If it prints your user JSON, you're authenticated.

## How to use

- Add `--json` to **any** command to get the raw API response for parsing
  (e.g. piping to `jq`). Without it, list commands print human-readable tables.
- Destructive commands (`delete`) prompt for confirmation; pass `--yes` to skip
  the prompt in non-interactive contexts.
- Run `mantis <group> --help` to see every option.

## Command reference

### Issues
```bash
mantis issue list                                   # all issues (paginated)
mantis issue list --project-id 2 --page-size 50
mantis issue list --filter assigned                 # assigned|reported|monitored|unassigned
mantis issue get 42                                  # one issue (full JSON)
mantis issue get 42 --select id,summary,description  # only some fields
mantis issue create --project-id 1 \
  --summary "Login button misaligned" \
  --description "Overlaps the footer on mobile." \
  --priority high --severity minor
mantis issue update 42 --status resolved --handler alice
mantis issue note-add 42 --text "Reproduced on iOS 17." --private
mantis issue note-delete 42 7
mantis issue tag-add 42 --tag regression --tag mobile
mantis issue monitor 42
mantis issue delete 42 --yes
```

### Projects
```bash
mantis project list
mantis project get 1
mantis project create --name "New App" --description "Greenfield"
mantis project delete 3 --yes
```

### Users
```bash
mantis user me            # the authenticated user
mantis user get 5         # by numeric id
mantis user get alice     # by username
```

### Server config
```bash
mantis config csv_separator
mantis config status_colors priority_enum_string   # multiple options at once
```

## Guidance for agents

- **Prefer `--json`** when you need to extract a field or chain commands; parse
  the JSON rather than scraping the table output.
- **Discover before mutating.** To find an issue/project id, run a `list` (or
  `--json | jq`) first; don't guess numeric ids.
- **Confirm destructive actions.** Only use `delete ... --yes` after the user
  has clearly asked to delete that specific resource.
- **Statuses, priorities, severities are names**, not numbers
  (e.g. `--status resolved`, `--priority high`). Valid values depend on the
  instance; read them via `mantis config status_enum_string priority_enum_string`.
- **Errors** surface as `Error: <method> <path> -> <status> ...` on stderr with
  a non-zero exit code; a config problem exits with code 2.
