# Requirements

Planning uses the supplied brief, references, and project documentation.
Authoring needs Blender with either a working Blender MCP connection or an
available Blender executable for an isolated background workflow. This skill
has no Python package dependencies to install.

- **Live scene.** Inspect the advertised tools. With Blender Lab MCP, first
  request the blend-file path and object summary. Verify the intended scene
  before using editing tools. A listed server alone does not establish a live
  bridge. Use the available viewport capture for visual checks.
- **File-based work.** Check the installed Blender executable with `--version`.
  For a supplied file, use an isolated background session with
  `--background --factory-startup --disable-autoexec`, a project-owned input
  copy, and a separate output path. Use `--python-exit-code 1` before a
  verification script so a script exception fails the check. A saved render or
  preview provides visual evidence when a live viewport is unavailable.
- **Target engine.** Use its documented importer or validation command when
  integration is requested and available. A standalone model needs no engine.

To set up a missing backend, follow the
[Blender Lab MCP setup](https://www.blender.org/lab/mcp-server/) or
[Blender installation guide](https://docs.blender.org/manual/en/latest/getting_started/installing/index.html)
with installation authority. Keep client activation scoped to the project.
