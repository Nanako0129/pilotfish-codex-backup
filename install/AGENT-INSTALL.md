# pilotfish-codex — Agent Install Runbook

> This runbook is for a Codex agent installing pilotfish-codex on a user's
> machine. Follow the steps in order, keep the approval gate, and preserve
> unrelated Codex configuration.

## Contents

- [What you are installing](#what-you-are-installing)
- [Updating an existing install](#updating-an-existing-install)
- [Step 1 — Preflight](#step-1--preflight)
- [Step 2 — Present the plan](#step-2--present-the-plan)
- [Step 3 — Apply](#step-3--apply)
- [Step 4 — Verify and hand off](#step-4--verify-and-hand-off)
- [Uninstall](#uninstall)

---

## What you are installing

pilotfish-codex ports remora's eight-role model and reasoning map to native
Codex custom agents. The main session uses Sol while its reasoning effort stays
under the user's control.

| Target | Change |
|---|---|
| `~/.codex/config.toml` | Offer to set `model = "gpt-5.6-sol"`; enable multi-agent support; set a four-thread, one-leaf-generation limit |
| `~/.codex/agents/` | Install `Explore`, `scout`, `plan-verifier`, `security-reviewer`, `mech-executor`, `executor`, `verifier`, and `security-executor` |
| Active global instruction file | Insert one `### Orchestration` block between `pilotfish-codex:begin` and `pilotfish-codex:end` markers |

The source of truth is the repository's [templates](../templates) directory.
When running inside a local clone, use those files directly. Otherwise fetch
every template from the same Git ref as this runbook.

> **Commit pinning:** If the install prompt names a tag or commit SHA, fetch
> `VERSION`, `CHANGELOG.md`, and every template from that exact ref. Never mix a
> pinned runbook with templates from `main`.

> **Codex permission boundary:** Read-only roles set
> `sandbox_mode = "read-only"`, but a live parent-session permission override
> can supersede a custom agent default. Report the active parent permission
> mode in the plan; do not describe the port as an absolute tool allowlist.

## Updating an existing install

Before the normal preflight, inspect both global instruction candidates:

```text
~/.codex/AGENTS.override.md
~/.codex/AGENTS.md
```

Search for `pilotfish-codex v` inside the marker block. A stamp such as
`<!-- pilotfish-codex v1.1.0 -->` is the installed version; markers without a
stamp mean a pre-v1.0.0 install. Fetch `VERSION` and `CHANGELOG.md` from the
same ref as the templates. If the installed version is current, report that and
stop. Otherwise show the relevant changelog entries and continue.

An update is idempotent: identical agent files are skipped, the marked policy
block is replaced in place, and only pilotfish-codex-owned config keys are
considered. Show diffs for customized files before replacing them.

## Step 1 — Preflight

Gather the current state without writing:

1. Run `codex --version`. Require Codex CLI 0.144.1 or newer, the verified
   baseline for this template schema, GPT-5.6 `max` effort, and multi-agent
   depth controls. Stop before the write plan if the version is missing, older,
   or unparsable.
2. Read `~/.codex/config.toml`. Record `model`,
   `model_reasoning_effort`, `features.multi_agent`,
   `agents.max_threads`, and `agents.max_depth`. Preserve every unrelated key
   and table.
3. Determine the active global instruction file. A non-empty
   `~/.codex/AGENTS.override.md` wins; otherwise use `~/.codex/AGENTS.md`.
   Resolve symlinks before backup or editing. If marker blocks exist in both
   files or either file has multiple begin markers, stop and ask before
   continuing.
4. Inspect every `~/.codex/agents/*.toml` file and parse its `name` field.
   Record filename collisions and name collisions for all eight roles. If an
   existing file differs from the matching template, include its diff in the
   plan. Treat a v1.0.x `explore.toml` with `name = "explore"` as a legacy
   migration target, not a ninth role.

The expected routing contract is:

| Role | Model | Effort | Sandbox default |
|---|---|---|---|
| `Explore` | `gpt-5.6-luna` | `low` | `read-only` |
| `scout` | `gpt-5.6-luna` | `low` | `read-only` |
| `plan-verifier` | `gpt-5.6-sol` | `medium` | `read-only` |
| `security-reviewer` | `gpt-5.6-sol` | `high` | `read-only` |
| `mech-executor` | `gpt-5.6-luna` | `medium` | Parent session |
| `executor` | `gpt-5.6-luna` | `max` | Parent session |
| `verifier` | `gpt-5.6-sol` | `high` | `workspace-write` for test reproduction |
| `security-executor` | `gpt-5.6-sol` | `max` | Parent session |

## Step 2 — Present the plan

Show a table with every target, exact action, and status: create, merge,
replace, overwrite, or skip. Include the backup paths and every customized-file
diff. State that the main-session reasoning effort will not be changed.

Do not write until the user approves the presented plan. Approval may authorize
overwriting colliding role files, but never infer that permission from the
initial request alone.

## Step 3 — Apply

### Backup and directories

Create the directories and preserve the first pre-install config plus an
every-run instruction backup:

```bash
mkdir -p ~/.codex/backups ~/.codex/agents
ls ~/.codex/backups/config.toml.pilotfish-codex-* >/dev/null 2>&1 || \
  cp ~/.codex/config.toml \
  ~/.codex/backups/config.toml.pilotfish-codex-$(date +%Y%m%d-%H%M%S) \
  2>/dev/null || true
cp "<resolved-active-global-instruction-file>" \
  ~/.codex/backups/AGENTS.md.pilotfish-codex-$(date +%Y%m%d-%H%M%S) \
  2>/dev/null || true
```

If `config.toml` did not exist, record that fact for uninstall. Do not create a
fake pristine backup.

### Merge config.toml

Use [templates/config.snippet.toml](../templates/config.snippet.toml) as the
canonical values. Perform a TOML-aware key merge; do not append root keys after
an existing table and do not rewrite unrelated sections.

| Key | Merge rule |
|---|---|
| `model` | If absent, set `"gpt-5.6-sol"`. If different, apply the user's approved keep-or-replace choice. |
| `model_reasoning_effort` | Never add, remove, or change it; remora leaves main-session effort to the user. |
| `features.multi_agent` | If absent, set `true`. If `false`, change it only when the approved plan says so. |
| `agents.max_threads` | If absent, set `4`. If different, change it only when approved. |
| `agents.max_depth` | If absent, set `1`. If different, change it only when approved; `1` enforces leaf-only delegation. |

### Install agent files

Write the eight files from `templates/agents/` to
`~/.codex/agents/<same-name>.toml`.

| Existing state | Action |
|---|---|
| No file and no name collision | Create from the template |
| Matching file is byte-identical | Skip as current |
| Matching file differs | Apply the approved overwrite choice |
| Another filename declares the same `name` | Stop unless the approved plan explicitly resolves the collision |
| Legacy v1.0.x `explore.toml` | After `Explore.toml` is installed, delete it only if it matches a released v1.0.x template; otherwise show the diff and follow the approved migration choice |

### Install the orchestration block

Use
[templates/agents-md.orchestration.md](../templates/agents-md.orchestration.md)
as the canonical marked block.

| Marker state in active global instruction file | Action |
|---|---|
| File missing or empty | Create it with the canonical block |
| No marker pair | Append the block with one separating blank line |
| Exactly one valid pair | Replace that pair and its contents only |
| Multiple, unmatched, or cross-file marker pairs | Stop and ask; never use a greedy replacement |

Do not modify content outside the markers.

## Step 4 — Verify and hand off

Run structural and runtime-aware checks:

```bash
codex --strict-config doctor --summary
```

Then parse `~/.codex/config.toml` and all eight agent TOMLs with a TOML parser.
Verify the exact name, model, effort, and sandbox defaults from the routing
table. Confirm `agents.max_depth = 1`, confirm the active instruction file has
exactly one marker pair, and read back the version stamp.

Tell the user to start a fresh Codex session. Agent definitions and global
instructions are discovered at session start, so an already-running task does
not prove the new install. Summarize changes, skips, approved overwrites,
permission-mode caveats, and backup locations.

## Uninstall

Delete only installed agent files that still match the templates; show a diff
before deleting customized files. Remove only the marked orchestration block.

For `config.toml`, restore the four pilotfish-codex-owned keys from the oldest
`config.toml.pilotfish-codex-*` backup. If no pristine backup exists, remove
keys that did not exist before installation and preserve everything unrelated.
Never restore the whole backup over a config that may have gained later user
changes.
