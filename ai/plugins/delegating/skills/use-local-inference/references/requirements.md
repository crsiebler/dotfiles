# Requirements

Only execution needs Python 3.11+ with the standard library and one available
backend. Check `python3.11 --version` or `py -3.11 --version`, then use the
[probe](requests.md). Installation of Craft requires neither runtime. A probe
checks local prerequisites without generating a reply. It cannot guarantee
capacity or successful generation.

- **Apple** requires the licensed system `/usr/bin/fm` on supported macOS with
  Apple Intelligence and the on-device model available. Check `fm respond --help`.
  The adapter requires an unset default model provider, stdin, non-streaming
  output and the on-device token counter. It always selects `--model system`
  for generation. No PCC or custom provider. For structured output, run
  from an authorized writable project directory. The CLI requires a schema
  file, created in a private temporary directory there and cleaned up on exit.
  Only the input schema is written. Keep its contents non-sensitive.
- **Ollama** requires a trusted, already running local daemon and an explicitly
  installed, tagged completion model. Use a version supporting the
  [local source selector](https://github.com/ollama/ollama/blob/main/internal/modelref/modelref.go)
  and [server routing checks](https://github.com/ollama/ollama/blob/main/server/routes.go).
  The adapter verifies the exact tag, nonzero size and model metadata before
  sending data. It rejects remote markers and requests `name:tag:local` for both
  details and generation to prevent a cloud alias from taking over. Never retry
  without that suffix. Trust the daemon and its configuration independently.
  A loopback proxy or malicious service can misrepresent where inference runs.
  Use only a known local installation. Skip forwarded ports and tunnels.

For separate, user-managed setup consult [Python](https://www.python.org/downloads/),
[Apple's CLI guide](https://developer.apple.com/videos/play/wwdc2026/334/) or
[Ollama](https://docs.ollama.com/quickstart). This workflow does no provisioning,
model pulls, license acceptance, configuration changes, server startup or restarts.

## Permissions

Respect sandbox and approval controls. On Galena, sandboxed `fm` returned
`ModelManagerError 1008` while the same synthetic token count worked outside
the sandbox. This error alone does not establish the cause on other hosts.
Report it. If allowed, request approval only for the exact bounded invocation,
with a synthetic probe first when appropriate. For denied loopback access
limit any request to the selected local endpoint and operation. Do not silently
escalate, request blanket execution, disable SIP, change firewall settings or
work around a denial. Do other independent work if access is unavailable.
