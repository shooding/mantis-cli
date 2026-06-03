# mantis Agent Skill

[`mantis/SKILL.md`](mantis/SKILL.md) is an [Agent Skill](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills):
a portable `SKILL.md` file that teaches an AI coding agent how to drive the
`mantis` command. The same file works across Claude Code, OpenAI Codex, and
OpenCode — they all read the same format (YAML frontmatter with `name` +
`description`, followed by Markdown instructions) and several of them scan
overlapping directories.

> Prerequisite for all agents: `pip install mantishub-cli` and set `MANTIS_URL`
> / `MANTIS_API_KEY` (see the repo [README](../README.md)). The skill only tells
> the agent *how* to use the command — the command still has to be installed and
> configured.

## Claude Code

Claude Code discovers skills under `~/.claude/skills/` (personal) and
`.claude/skills/` (per project). Drop the skill folder into either location:

```bash
# personal (available in every project)
mkdir -p ~/.claude/skills && cp -r skills/mantis ~/.claude/skills/

# or per-project (commit it with your repo)
mkdir -p .claude/skills && cp -r skills/mantis .claude/skills/
```

Claude auto-activates the skill when a task matches the `description`, or you can
invoke it explicitly with `/mantis`. Docs: <https://code.claude.com/docs/en/skills>.

## OpenAI Codex

Codex (skills GA since Dec 2025) loads skills from `~/.agents/skills/` and
auto-applies one when the task matches its `description`:

```bash
mkdir -p ~/.agents/skills && cp -r skills/mantis ~/.agents/skills/
```

In the Codex CLI/IDE, list skills with `/skills` or mention one with `$mantis`.
Docs: <https://developers.openai.com/codex/skills>.

## OpenCode

OpenCode scans multiple skill roots, including the Claude and Codex (`.agents`)
locations, so if you installed for either of the above it already works. To
install explicitly:

```bash
# project-local
mkdir -p .opencode/skills && cp -r skills/mantis .opencode/skills/

# or global
mkdir -p ~/.config/opencode/skills && cp -r skills/mantis ~/.config/opencode/skills/
```

OpenCode walks up from the working directory to the git root, reading
`.opencode/skills/*/SKILL.md`, `.claude/skills/*/SKILL.md`, and
`.agents/skills/*/SKILL.md`, plus the global `~/.config/opencode/skills/`,
`~/.claude/skills/`, and `~/.agents/skills/`. It loads the skill on demand via
its native `skill` tool. Docs: <https://opencode.ai/docs/skills/>.

## One install, multiple agents

Because the directories overlap, you can cover two agents at once:

- `~/.claude/skills/mantis/` → **Claude Code** *and* **OpenCode**
- `~/.agents/skills/mantis/` → **Codex** *and* **OpenCode**

## Troubleshooting

- The directory must contain `SKILL.md` (all caps) with both `name` and
  `description` in the frontmatter; `name` must match the folder (`mantis`).
- Restart the agent session after adding a skill so it re-scans.
- Confirm the underlying command works first: `mantis user me`.
