# Requirements

Planning needs the mesh description and the rig or importer contract. Authoring
needs an editable mesh and either an available Blender executable or a working
Blender connection. No extra Python packages are required. Obtain the rig
template and socket definitions from the project when compatibility is required.

With Blender Lab MCP, inspect the available tools and confirm the active file
and target objects before editing. For file-based work, check `blender --version`
and open an isolated copy using `--background --factory-startup --disable-autoexec`.
Pass `--python-exit-code 1` before a verification script so failures propagate.
Use preview images or the viewport for deformation assessment. Numeric checks
can demonstrate binding and transform behavior even when a view is unavailable.

For engine delivery use the target's supported skin format, importer and joint
limits. Keep fixture values out of production identities. With separately
authorized setup, follow the [Blender installation guide](https://docs.blender.org/manual/en/latest/getting_started/installing/index.html)
or [Blender Lab MCP guide](https://www.blender.org/lab/mcp-server/).
