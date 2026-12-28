# Manually remove old AI files

The installer retires only verified managed assets under the ownership rules
below. Use this guide to reconcile preserved or unverified old AI files.
`make clean` removes recognized shell and AI installer backups; it preserves
active AI files, inventories, unknown backups, and existing `.env` backups. See
[backup cleanup](../README.md#removing-backup-files) before running it.

Run only commands for individually reviewed paths. Do not paste this document as
a script or delete an entire configuration directory. If an AI agent performs
cleanup, approve the exact paths before any move, edit, uninstall, or deletion.

## OpenCode V2 legacy settings

After separately authorized V2 installation and verification of `cli.json`,
review `<OpenCode root>/tui.json`, `tui.jsonc`, and `opencode-notifier.json`.
These active legacy files are preserved by the installer and `make clean`.
Retain needed customizations/rollback copies and approve their exact paths before
removal. The former notifier and V1 image plugin entries disappear when the
managed `opencode.json` is replaced; do not delete plugin caches manually.
`make clean` recognizes timestamped backups of `cli.json` and both old JSON
files, while preserving active configuration. See [V2 checks](opencode-v2.md).

## 1. Locate your configuration

Save work and quit active OpenCode, Codex, and Ralph sessions. Do not install or
update configuration while removing files.

| Configuration | Default location | Override |
| --- | --- | --- |
| OpenCode | `$HOME/.config/opencode` | `$XDG_CONFIG_HOME/opencode` |
| Codex | `$HOME/.codex` | `$CODEX_HOME` |

Use Bash for the examples. Set these variables only after checking any overrides
used by your actual launcher:

```bash
opencode_root="${XDG_CONFIG_HOME:-$HOME/.config}/opencode"
codex_root="${CODEX_HOME:-$HOME/.codex}"
printf 'OpenCode: %s\nCodex: %s\n' "$opencode_root" "$codex_root"
ls -ld -- "$opencode_root" "$codex_root"
```

Stop if a path is empty, relative, `/`, or unexpected. Missing directories need
no cleanup. Inspect symlinks and their parents before acting; remove a reviewed
link itself without following it into its target.

## 2. Preserve customizations and credentials

Privately inspect selected files and compare them with the current repository.
Create a private archive outside all skill/agent discovery roots and outside Git:

```bash
# Choose a fresh directory name; stop if it already exists.
archive="$HOME/ai-config-backup-20260905"
(umask 077; mkdir -- "$archive")
```

Back up each selected configuration file before editing it. Use distinct names
for each origin and do not overwrite earlier backups. Configuration backups may
contain credentials; do not print them in chat or shared logs.

Preserve `$HOME/.env`, authentication stores such as Codex `auth.json`, shell
configuration, unrelated plugins, custom agents/skills, and project work including
Ralph's `plan.json`, `progress.txt`, and `memory.json`.

For user-level `AGENTS.md`, compare each installed copy with `ai/AGENTS.md` and
preserve customizations privately before an approved replacement. Earlier sources
used `ai/shared/instructions/personal.md` concatenated with `ai/codex/AGENTS.md` or
`ai/opencode/AGENTS.md`; the current installer copies the single `ai/AGENTS.md`
unchanged to both destinations. Do not delete active user instruction files or
the separate repository-root `AGENTS.md` as cleanup.

## Automatic managed retirement

1. Run `make preview-ai-cleanup`, optionally with `AI_TARGET=opencode` or `codex`.
   It reads source/ownership inventories and local skill trees without writing or
   running native CLIs. Native plugin registration checks occur during installation.
2. An authorized `make install-opencode`, `make install-codex`, or `make install-ai`
   installs current content and reconciles verified retirements. Keep native Craft
   plugins for Codex/Desktop; current bundles are not converted to standalone skills.
3. Skill retirement includes the selected private root and shared
   `$HOME/.agents/skills`. For `all`, OpenCode owns the private skill cleanup.
   Other private roots and project-local copies remain outside automatic cleanup.
   Inventory tree fingerprints establish ownership; names alone do not. The
   historical `analyze-review-feedback` migration is included. Unknown legacy
   versions, customized trees, and symlinks are reported and preserved.
4. Inspect `.install-ai-backups/<timestamp>/retired/` for verified skill archives
   and native plugin cache backups; retained plugin sources live under
   `.install-ai-backups/plugin-sources/`. Scoped `skills remove` reconciles metadata
   after exact-path archival. Native plugin removal uses Codex's own CLI only for
   previously recorded IDs now absent from the marketplace, with matching sources.
5. Restart and verify discovery. Preserve ownership inventories and backups for
   retries/rollback; malformed inventories block. Do not edit inventories to claim
   unrelated installations. When rollback is no longer needed, `make clean` removes
   recognized installer backups while preserving inventories. Follow the manual
   procedure below for preserved conflicts.

## 3. Remove selected old skills

These names were previously supplied by this repository:

```text
code-formatter-javascript-typescript  code-formatter-python
code-review-analyzer                 code-review-resolver
dev-browser                         exa
feature-implementer                  git-manager
godot-sprite-forge                   jira-daily-update
jira-task-init                       prd
ralph                               refactor-specialist
status-update                       subagents
test-driven-development             test-runner-pytest
test-runner-vitest
```

Inspect the `skills/` directory under each active configuration root. Also check
`$HOME/.agents/skills`, `$HOME/.claude/skills`, project-local skill directories,
and any additional locations configured in your harness. Same-named user skills
are not automatically obsolete.

Move one reviewed directory into your archive, including its scripts/references:

```bash
ls -ld -- "$opencode_root/skills/prd"
# Destination must not already exist.
mv -- "$opencode_root/skills/prd" "$archive/opencode-skill-prd"
```

Renaming it inside `skills/` can leave it discoverable. If you prefer permanent
removal, first back it up and inspect its contents, then delete only that path:

```bash
rm -r -- "$opencode_root/skills/prd"
```

For a symlink, use `rm --` without `-r` or a trailing slash. Do not turn the list
of names into a bulk deletion loop. Current sources live in `ai/plugins/`.
Skill cleanup is separate from command cleanup. Preserve `/review-pr` unchanged.

### Renamed web research skill

1. After a separately authorized installation or native plugin refresh, verify
   that `search-web` from `researching@craft` is available in the selected harness.
   Its source replaces `ai/plugins/researching/skills/use-exa/`; no compatibility
   alias or automatic installed-file deletion is provided.
2. Inspect `$opencode_root/skills/use-exa` and any `use-exa` copies in the other
   discovery roots listed above. OpenCode copies can remain beside `search-web`.
   Preserve customizations, including references, outside discovery roots and
   obtain exact-path approval before using the manual removal process above.
   A matching name alone is not permission to remove a user-authored skill.
3. For Codex, verify the registered `researching@craft` source checkout and use
   the installed CLI's supported native plugin refresh/replacement process with
   separate approval. Follow step 5 if an obsolete registration needs removal;
   do not delete caches manually or remove the active `craft` marketplace.
   Review separately installed standalone `use-exa` copies independently.
4. Quit and restart the selected harness and start a new Codex thread. Verify
   `search-web` discovery and absence of unwanted duplicates before discarding
   backups. Updating checkout sources alone does not clean installed copies.

### Consolidated coding workflows

Source retirement removes `implement-feature`, `develop-with-tests` and
`refactor-code` in favor of `develop-code`; keep `review-code`. The substantive
testing anti-pattern reference is preserved byte-for-byte in the new bundle.
No compatibility wrappers or new ownership fingerprints are installed.

1. Inventory the selected harness's registered `coding@craft` source, private
   skills and shared `~/.agents/skills`. Preserve customized old bundles, personal
   policy and native role copies outside discovery roots. Retain the pre-change
   source revision and existing installer backups for rollback.
2. Run the read-only `make preview-ai-cleanup` with the intended `AI_TARGET` when
   useful. Separately authorize `make install-codex`, `make install-opencode` or
   `make install-ai` for coordinated coding-bundle, personal-policy and native-role
   activation. No installation is implied by source retirement.
3. Authorized installation uses the existing checkout-bound managed inventory to
   archive/remove verified old skills in its selected private root and the shared
   root. Shared removals affect every harness reading that root. Old copies without
   matching recorded ownership, customized trees and symlinks are preserved for
   reconciliation; do not manufacture inventory entries or infer ownership from
   a matching name. Keep other private roots or custom discovery paths
   outside the selected target unchanged unless separately authorized.
4. For Codex, use supported native plugin management for `coding@craft`. If the
   installed snapshot remains stale, preview exact native replacement actions and
   obtain scoped approval. Never manually delete caches or remove the whole active
   marketplace. For OpenCode, use the existing directory-based skill copies.
5. Restart the harness and start a fresh task. Verify `develop-code`, its feature,
   bugfix, refactor and testing references, independent `review-code` scopes/lenses,
   and updated roles/personal policy. Check every active discovery root for old
   development entries. Source checks do not prove this installed state.
6. Preserve any remaining old installed tree, review its exact path and obtain
   separate removal approval before manual reconciliation. Never remove the active
   `develop-code` or `review-code` copy. Retain retirement archives under
   `.install-ai-backups/<timestamp>/retired/`, changed files in the adjacent
   `skills/` and `shared-skills/` directories, and plugin snapshots under
   `.install-ai-backups/plugin-sources/` until verified.
7. To roll back, inspect those retained source/configuration backups, preview the
   exact restore and native plugin/copy operations, then obtain scoped approval.
   Restore a coherent policy/roles/skills set using supported installation methods;
   restart and verify discovery again. Do not rewrite Git history, restore old
   entries beside the new ones without reviewing duplicate discovery, or discard
   customized assets. Backup deletion remains separately approved.

### Combined review feedback skill

1. Preserve customized `analyze-review-feedback` and `resolve-review-feedback`
   copies, including references, outside discovery roots before activation.
2. With separate installation authorization, refresh `coding@craft` through
   native Codex plugin management or copy OpenCode skills using the documented
   installer. The source merge does not update already loaded instructions.
3. Restart the selected harness and start a new Codex task. Verify that
   `resolve-review-feedback` advertises both assessment and resolution, and its
   bundled `references/github.md` loads. Keep the active same-named skill.
4. Inspect old `analyze-review-feedback` copies in each discovery root, including
    `$opencode_root/skills/analyze-review-feedback` and standalone user copies.
    Authorized installation automatically archives/removes copies matching the
    checked historical fingerprint in its cleanup roots. Obtain exact-path removal
    approval for remaining customized/unverified copies after preserving them;
    use the manual process above. No compatibility alias is provided.
5. Verify unique discovery after cleanup and retain needed rollback backups.
   Never delete plugin caches manually or remove the active marketplace.

### Producing and document rollout

1. Preserve customized installed media, skill-authoring and document bundles outside
   discovery roots, along with any rollback backups. Source relocation changes
   audio/sprite ownership from coding to producing while retaining the same names.
2. Separately authorize coordinated activation of `coding@craft`, `researching@craft`
   and `producing@craft`, or the OpenCode copies, using the
   [activation steps](ai-configuration.md#producing-and-document-skill-activation).
   Use the native Codex manager for any reviewed replacement; never manually delete
   plugin-cache directories or remove the whole active marketplace by default.
3. Restart the harness and use a new Codex task. Verify the
   [current producing skills](ai-configuration.md#six-plugins-and-skill-names),
   create-skill in coding, and four document readers in researching. Check that
   audio/sprite command references still resolve by their unchanged skill names.
4. Inspect separately installed standalone copies and any unwanted duplicates in
   verified discovery roots. Do not delete active `$opencode_root/skills/create-audio`
   or `$opencode_root/skills/create-sprites` solely because their source plugin moved.
   Compare actual content and preserve customizations before proposing removal.
5. Preview exact obsolete paths/plugin IDs and obtain scoped removal approval.
   Apply only that approved cleanup, then recheck discovery before discarding any
   unneeded backups. Installation, dependency setup and cleanup are separate actions;
   no broad name-based deletion loop or automatic migration is provided.

### Renamed OpenCode commands and sprite agent

After preserving customizations and verifying an authorized installation of the
replacements, review these exact obsolete installed paths under the verified
`opencode_root` from step 1 (default `$HOME/.config/opencode`):

| Obsolete installed path | Replacement |
| --- | --- |
| `$opencode_root/commands/godot-sprite.md` | `$opencode_root/commands/create-sprite.md` |
| `$opencode_root/commands/prd.md` | `$opencode_root/commands/define-requirements.md` |
| `$opencode_root/commands/ralph.md` | `$opencode_root/commands/plan-work.md` |
| `$opencode_root/commands/pull-request.md` | `$opencode_root/commands/ship.md` |
| `$opencode_root/commands/subagents.md` | `$opencode_root/commands/find-agents.md` |
| `$opencode_root/agents/godot-sprite-artist.md` | `$opencode_root/agents/sprite-artist.md` |

Back up each reviewed file outside discovery roots and obtain explicit approval
before manually removing that exact path. The installer neither migrates nor
deletes these files and installs no aliases. Do not bulk-delete commands or agents.
Preserve the active review-pr command and bundled subagents discovery helper.
Retired runner/agent cleanup follows the exact-path inventory below; project
plans and historical execution data are not command aliases.

### Consolidated PowerShell agents

1. Use the [current role contracts](../ai/plugins/delegating/skills/use-subagents/references/core-roles.md). Verify
   native execution plus the PowerShell language/UI references, and
   auditor plus the inspection-only security reference, after authorized
   installation. Preserve their distinct permission boundaries.
2. Compare each old installed file with any personal customizations and preserve
   needed copies outside discovery roots. Use the verified roots from step 1.
3. Obtain explicit approval for each exact path below before manual removal.
   Repository source retirement does not authorize deleting installed copies.

| Obsolete installed path | Replacement |
| --- | --- |
| `$codex_root/agents/powershell-5.1-expert.toml` | `Native Codex worker + PowerShell skills` |
| `$codex_root/agents/powershell-7-expert.toml` | `Native Codex worker + PowerShell skills` |
| `$codex_root/agents/powershell-module-architect.toml` | `Native Codex worker + PowerShell skills` |
| `$opencode_root/agents/powershell-5.1-expert.md` | `Native OpenCode general/build + PowerShell skills` |
| `$opencode_root/agents/powershell-7-expert.md` | `Native OpenCode general/build + PowerShell skills` |
| `$opencode_root/agents/powershell-module-architect.md` | `Native OpenCode general/build + PowerShell skills` |

4. Review project-local registrations separately, restart the selected harness,
   and verify discovery without duplicates. No automatic deletion, global cleanup,
   compatibility aliases, or historical `prd.json`/`progress.txt` rewrites occur.

## 4. Review old Codex agents and configuration

sprite-artist is the only current OpenCode-only native role. Inventory obsolete
generated Codex copies of that role and former runner roles by declared name,
preserving customizations before any exact-path removal. The retired runner and
story role are listed in the retirement section below.

Keep the five custom roles: researcher, planner, reviewer, auditor and operator. Auditor retains inspection-only metadata; reviewer supports
authorized focused checks. OpenCode also retains the minimal sprite-artist
provider adapter. Source replacement does not automatically remove retired
installed roles. Follow [core-role activation](#core-role-activation).

Privately inspect user/project `config.toml` and companion profiles for obsolete
`[agents.<role>]` tables and `config_file` references. Aliases may use different
names. Resolve relative paths against the containing configuration, then remove
only confirmed obsolete registrations in an editor.

If a previous installation supplied `$codex_root/ralph.config.toml`, review and
back it up before removing that exact profile. The current installer does not
install it or scan for old copies. Also remove any explicit selection of the
`ralph` profile from your launcher; preserve `config.toml`, credentials, and
unrelated profiles.

Also review old Jira/PostgreSQL launchers and associated fields in both harnesses.
Current `jira` uses Atlassian Rovo v2; `postgresql` uses the built local Node
[mcp-suite](https://github.com/crsiebler/mcp-suite) server at
`$HOME/Repositories/mcp-suite/servers/postgresql/dist/servers/postgresql/src/index.js`.
Back up customizations and approve exact config edits before removing obsolete
CrystalDBA/Docker commands, `DATABASE_URI` mappings, headers, or other old fields.
Preserve unrelated settings and approval rules. The current database connection
still uses `POSTGRESQL_CONNECTION_STRING`; do not remove it indiscriminately.

AWS and Elastic MCP definitions are intentionally absent from current sources,
but the installer preserves unrelated installed entries rather than deleting them.
Privately review retained `aws`/`elastic` entries in both harnesses and project
overrides, preserve needed customizations, and approve each exact configuration
edit before removal. Old `AWS_PROFILE`, `AWS_REGION`, `ELASTIC_MCP_URL`, and
`ELASTIC_MCP_AUTHORIZATION` example exports are no longer supplied. Check their
other consumers before any separately approved cleanup of private environment
files; do not remove AWS profiles or credential stores as part of this cleanup.

Old `JIRA_API_TOKEN`, `JIRA_BASE_URL`, and `JIRA_EMAIL` exports are unnecessary for
Rovo OAuth, but other projects may still use them. Remove such exports only after
checking their consumers. Do not remove the entire `.env` or revoke credentials
as part of file cleanup.

## 5. Remove old plugin registrations through their manager

Inspect the installed CLI's help and selected configuration:

```bash
CODEX_HOME="$codex_root" codex plugin list
CODEX_HOME="$codex_root" codex plugin marketplace list
CODEX_HOME="$codex_root" codex plugin remove --help
CODEX_HOME="$codex_root" codex plugin marketplace remove --help
```

After checking the exact plugin ID and backing up customizations, use its native
uninstall command. For example, replace this placeholder with the reviewed ID:

```bash
CODEX_HOME="$codex_root" codex plugin remove 'PLUGIN@MARKETPLACE'
```

Marketplace removal is a separate decision; inspect its dependents first. Do not
delete caches manually or remove the active `craft` marketplace by default. Use
the corresponding manager for skills/plugins installed by other tools.

## 6. Remove the old global subagents helper

Inspect without executing the old program:

```bash
command -v subagents
ls -ld -- /usr/local/bin/subagents
```

If it is the old executable installed by this repository, back it up if needed,
then remove exactly that file:

```bash
sudo rm -- /usr/local/bin/subagents
```

Check a symlink's target separately and preserve the target. If another package
manager owns the executable, use that manager instead. Handle the retired runner executable under its separate exact-path cleanup scope.
The current discovery helper is bundled with the `use-subagents` skill.

## 7. Remove selected backups

Keep rollback copies until you have verified the current configuration. Inspect
adjacent `*.backup.<timestamp>` files and directory backups under the configuration
roots, including agent/command subdirectories. Older installs may also have left
`.zshrc.backup.*`, `.env.backup.*`, or binary backups under `/usr/local/bin`.

Check both directories under OpenCode's `.install-ai-backups/<timestamp>/`.
`skills/` holds changed files from OpenCode's private copies. `shared-skills/`
holds changed files from `$HOME/.agents/skills`. Earlier manual cleanup may have created
`.install-ai-retired-skills/`, `.install-ai-retired-agents/`, or separate archives.
Inspect these individually; they may contain custom work or secrets.

Delete only reviewed backups using their full names, without wildcard deletion.
For example, if this exact file exists and is the approved backup:

```bash
ls -ld -- "$opencode_root/opencode.json.backup.20260905T120000"
rm -- "$opencode_root/opencode.json.backup.20260905T120000"
```

Inspect directory backups before removing their contents. Do not pipe a directory
listing into a deletion command or remove an entire configuration root.

## 8. Verify

Follow [current installation](ai-configuration.md), restart the selected harness,
and use a new Codex thread. Verify expected skills and agents are available and
duplicates are gone. No model invocation, live MCP call, or installation is needed
merely to inspect the filesystem. Keep private backups until verification is done.

## Retired runner and story role

Source retirement removes the runner, its two native agents, recovery command and
skill, and dedicated story-reviewer role. The review-story skill now supplies the
contract to reviewer, which permits authorized focused verification. Coordinate coding plugin
refresh with native role/policy installation; plugin refresh alone leaves stale
no-test instructions. Installation remains separately authorized.

Before deleting installed remnants, inventory the actual configured roots,
preserve customizations and obtain exact-path removal authority. Candidate paths:
the installed ralph executable (historically /usr/local/bin/ralph), OpenCode
agents/ralph.md, agents/ralph-reviewer.md, agents/story-reviewer.md,
commands/recover-ralph.md, Codex agents/story-reviewer.toml, and discovered
recover-ralph skill copies. Never delete plugin caches manually. Managed skill
retirement uses installer inventories; native role and executable cleanup is not
automatic. Keep user-created plans, historical archives, stop/outcome files and
Git metadata controls unless separately reconciled and authorized. Do not kill or
restart a still-running process as a cleanup shortcut.

Verify unique review-story discovery, callable generic reviewer and its
runtime permissions after restart in a fresh session. Plain session invocation
must work without /goal. Test inspection-only and scoped execute modes in an
authorized disposable project before claiming installed behavior.

## Core-role activation

Source changes leave installed configuration unchanged. Inspect the actual
installed catalog against current source roles using validated roots. Expand
exact paths and compare content before proposing deletion; a name is not proof
of ownership. Inspect project registrations separately.

Coordinate all five affected plugin refreshes/copies and five native role files
under installation authority. Preserve customizations, changed-copy backups,
retirement archives and coherent rollback sources. Keep the sprite-artist
adapter and its ask permissions. Restart and verify unique skills and callable
core roles in a fresh session; exercise reviewer continuation and auditor limits
only within a separately scoped validation task.

Remove obsolete installed files only under exact-path authorization. Do not
edit inventories, manually delete caches, replace whole roots, create aliases or
rewrite historical review evidence. Old code-reviewer provenance remains valid
for archived enrolled runs; new execution requires reviewer.
