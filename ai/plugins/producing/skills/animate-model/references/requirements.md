# Requirements

A motion brief and rig description suffice for planning. Authoring needs an
editable model with compatible controls or movable objects and an available
Blender backend. This skill requires no additional Python packages.

Locomotion requires inspectable biomechanics evidence for the movement.
Use supplied studies, footage or motion data, or available research tools
to find matching primary evidence. See [locomotion](locomotion.md).
The [motion checker](motion-checks.md) runs with Blender's bundled Python
and `bpy`/`mathutils`. Its optional plan-only command also runs under ordinary
Python 3.11+ with the standard library. Check `python3 --version` if using
that path. A project sampler can provide the same automated checks in other
environments. State any missing measurement capability.

- **Live scene.** Inspect the exposed Blender MCP tools. Confirm that the
  blend-file and target object match the request before inspecting the rig and
  actions. Use viewport capture or a preview sequence to evaluate motion.
- **File-based work.** Verify the Blender binary with `--version`. Use an
  isolated background process with `--background --factory-startup
  --disable-autoexec` for a project-owned input copy. Save to a separate path.
  Pass `--python-exit-code 1` before a verification script; independently load the
  exported clip to sample it. Match Blender data access and exporter options to
  the installed version.
- **Runtime verification.** Use the target project's rig definition, clip
  conventions, sidecar if required, and importer or playback checks. When only
  Blender is available, report the round-trip result and leave engine playback
  explicitly unverified.

With separately authorized setup, use the [Blender Lab MCP installation
instructions](https://www.blender.org/lab/mcp-server/) or the
[Blender installation guide](https://docs.blender.org/manual/en/latest/getting_started/installing/index.html).
