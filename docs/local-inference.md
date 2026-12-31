# Optional local text inference

Use [use-local-inference](../ai/plugins/delegating/skills/use-local-inference/SKILL.md)
when a small batch needs language interpretation and the primary agent can
check the results against the supplied records. Examples include tagging
issues, extracting fields from prose and condensing repetitive logs. Use
ordinary code for exact matches, fixed records and calculations. Keep
independent research, implementation and review in the native workflow.

The `delegating` plugin ships one Python 3.11 standard-library helper. It
does not change the session model, add a provider to either harness, start
a server or require a new role. There is no global configuration. The caller
chooses the backend and model on each request. Missing or unauthorized
runtimes leave the other skills usable.

## Running from the checkout

From the repository root on macOS with Apple Intelligence and licensed `fm`,
try a synthetic summary.

```sh
helper=ai/plugins/delegating/skills/use-local-inference/scripts/local_inference.py
printf '%s' '{"backend":"apple","model":"system","task":"summarize","text":"Three jobs waited. Two finished. One timed out."}' | python3.11 -I -B "$helper"
```

On Windows with a trusted, already running local Ollama server, replace the
example tag with the exact installed tag before probing it.

```powershell
$helper = 'ai/plugins/delegating/skills/use-local-inference/scripts/local_inference.py'
'{"backend":"ollama","model":"gemma4:e2b","task":"probe"}' | py -3.11 -I -B $helper
```

For installed use, resolve the script from the skill advertised by the active
harness. See the [request contract, generation examples and adapter guide](../ai/plugins/delegating/skills/use-local-inference/references/requests.md)
and [prerequisites and permission handling](../ai/plugins/delegating/skills/use-local-inference/references/requirements.md).
The helper accepts UTF-8 JSON on stdin and returns one JSON object. The caller
must verify even valid structured output. Do not run generated commands, write
the response to files or pass sensitive records.

Apple generation uses `--model system`. The CLI reads only the schema from
a temporary file in the current project directory. The wrapper uses a conservative
4,096-token ceiling that can be lower than the device's maximum.
[Apple CLI and structured generation](https://developer.apple.com/videos/play/wwdc2026/334/)

A loopback Ollama daemon can serve remote models. The adapter checks
`/api/tags` and `/api/show`, rejects remote metadata, and appends the
[local source selector](https://github.com/ollama/ollama/blob/main/internal/modelref/modelref.go)
on both show and generation. Use a trusted daemon supporting that
[routing guard](https://github.com/ollama/ollama/blob/main/server/routes.go).
Older versions may fail. No fallback to an unqualified tag, another provider
or a cloud agent is attempted.

## Qualification on Galena

On 2026-12-31, macOS 27.2.1 and Python 3.11.16, the sandbox returned
`ModelManagerError 1008`. With narrow approval outside the sandbox the
same synthetic input counted 13 tokens and the wrapper probe succeeded.
A separate single-issue test returned `{"label":"bug"}`. An initial
file-descriptor schema experiment failed. The regular-file schema transport
passed the synthetic tests below.

| Synthetic task | Direct Python correct | Direct median | Apple correct | Wrapper total | Inside fm respond | Other work | Prompt count |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Label issue titles | 3/4 | 1.875 µs | 4/4 | 789.16 ms | 522.26 ms | 266.90 ms | 83 |
| Extract fixed owner and day | 2/2 | 0.334 µs | 2/2 | 481.55 ms | 434.44 ms | 47.11 ms | 51 |

The first two [evaluation cases](../tests/fixtures/workflow_skill_evals/use-local-inference/evals.json)
contain the exact instructions, inputs, schemas and answers. The other cases
specify routing boundaries for future harness evaluation. The comparison
called the source wrapper directly. It does not measure installed discovery.

- Direct measurements used the median of 1,001 in-process calls per case.
  The first matching lowercase substring group won. The bug group used
  `crash`, `error` and `freeze`, feature used `add` and `support`, and docs
  used `docs` and `tutorial`. This left the disappearing window unclassified.
  The second baseline split lines at a colon and space and lowercased keys.
  Neither baseline used a model.
- Each Apple case ran once, in order, with greedy sampling and no retries.
  The labels were `bug, feature, docs, bug`. Extraction returned `Mina` and
  `Friday`. The second case deliberately forced a model for comparison.
  Both cases passed independent schema and expected-value checks.
- A monotonic clock measured request serialization through wrapper return,
  excluding interpreter startup, approval time and human or agent review.
  Other work includes provider and help checks, token counting (250.07 and
  30.96 ms), temporary schema handling and validation. The CLI reports prompt
  counts here. Total input and completion tokens were unavailable.
- The prior user-supplied four-issue result of 0.76 s used a different run.
  There is no controlled speedup, cost or Codex/Grok token-saving estimate.
  No cloud comparison was run. These tasks were too small to justify a
  separate agent, and a comparable cost and token trace was unavailable.

**Ollama and Fractal remain unqualified live.** Galena refused a loopback
connection on port 11434. No server was started. Windows and Linux were not
available for a live run. [Offline tests](../tests/local_inference_test.py)
cover the transport and safety contract with doubles. On an available host,
probe the selected local tag and run the same synthetic cases before drawing
performance or compatibility conclusions.
