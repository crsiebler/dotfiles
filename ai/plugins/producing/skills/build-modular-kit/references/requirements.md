# Requirements

Planning needs the consumer's unit system, grid and placement conventions.
Authoring needs Blender and a writable project output directory. Use an available
Blender MCP connection after confirming the intended scene, or use an installed
Blender executable with an isolated working file. No Python add-on is required
for procedural measurements in Blender.

For background runs, check `blender --version`, use `--background
--factory-startup --disable-autoexec`, and put `--python-exit-code 1` before
the test script. Open exports in a clean scene and build test assemblies from
those imported modules. Capture the intended camera view to evaluate visible
seams. Actual collision, navigation and engine lighting checks require the
project's importer, scene and runtime. Use existing project tools when available.

For authorized setup see the [Blender installation guide](https://docs.blender.org/manual/en/latest/getting_started/installing/index.html)
and [Blender Lab MCP setup](https://www.blender.org/lab/mcp-server/).
