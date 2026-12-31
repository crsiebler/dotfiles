# Request contract

Run `scripts/local_inference.py` from a separate project working directory.
Send one UTF-8 JSON object on stdin. Assemble it with a JSON encoder for real
inputs. These literal examples use synthetic data only. Use the absolute path
of the loaded script for `helper`.

## Apple on macOS

```sh
helper='/absolute/path/to/use-local-inference/scripts/local_inference.py'
printf '%s' '{"backend":"apple","task":"probe"}' | python3.11 -I -B "$helper"
printf '%s' '{"backend":"apple","model":"system","task":"classify","instruction":"Choose bug or docs.","text":"The app crashes when opening a file.","schema":{"type":"object","properties":{"label":{"type":"string","enum":["bug","docs"]}},"required":["label"],"additionalProperties":false}}' | python3.11 -I -B "$helper"
```

## Ollama on Windows, Linux or macOS

Use an exact locally installed tag in place of `gemma4:e2b`. In PowerShell
the following ASCII inputs also work with legacy pipe encodings. Use a UTF-8
pipe for non-ASCII records.

```powershell
$helper = 'C:\path\to\use-local-inference\scripts\local_inference.py'
'{"backend":"ollama","model":"gemma4:e2b","task":"probe"}' | py -3.11 -I -B $helper
'{"backend":"ollama","model":"gemma4:e2b","task":"summarize","text":"Three jobs waited for a lock. Two later finished. One timed out.","timeout":20}' | py -3.11 -I -B $helper
```

On a POSIX shell pipe the same JSON with `printf '%s'` as above.

## Fields and limits

| Field | Contract |
| --- | --- |
| `backend` | Required selection, `apple` or `ollama`. No default or fallback. |
| `model` | Apple accepts only `system` and uses it if omitted. Ollama requires an exact `name:tag`, optionally namespaced. No source suffix or cloud tag. |
| `endpoint` | Ollama only. Default `http://127.0.0.1:11434`. Only `http://127.0.0.1:PORT` and `http://[::1]:PORT`. No DNS, proxies, redirects or environment overrides. |
| `task` | `probe` takes only the fields above and optional timeout. `generate`, `summarize`, `classify` and `extract` require `text`. |
| `text`, `instruction` | Nonempty source string and optional directive of up to 1,000 characters. Keep source data out of the directive. |
| `timeout` | Positive seconds up to 120, default 30. Remaining time applies to each subprocess or HTTP operation. Socket timeouts bound inactivity. A trickling response can overrun the deadline and will be discarded. |
| `schema` | Optional closed JSON Schema object as above. Use exactly `type`, `properties`, `required` and `additionalProperties: false`. Require every field. Use 1–16 ASCII names beginning with a letter, then letters, digits or underscores, up to 48 characters. Values may be strings with optional string enum, integers, booleans or one-dimensional arrays of those types. No other constraints. |

Requests are limited to 32 KiB, schemas to 2,048 characters when reserialized
with Python JSON defaults, model text to 8 KiB and Ollama responses to 256 KiB.
The adapter checks context before generation with headroom for 512 reply
tokens and 256 framing tokens per request. Apple counts the prompt with
`fm count-tokens` and uses a conservative 4,096-token ceiling plus a byte
estimate for schema cost. Its CLI lacks a generation token cap. Ollama uses
a UTF-8 byte estimate, the lower of the reported model context and 8,192,
a 512-token output cap and disabled truncation and context shifting. These
are per-call bounds. Runtime templates and tokenizers can still cause overflow.

Exit 0 returns `status` of `ok`, backend, model and either `capabilities`
(`schema` and effective `context_tokens`) or `output` and `usage`.
Schema support describes the adapter and API, subject to runtime acceptance.
The wrapper independently parses and validates JSON before returning an object.
Without a schema the output is text. Apple `prompt_count` excludes schema,
framing and completion. Ollama reports `input_tokens` and `output_tokens`
only when supplied by the server. Missing metrics are unknown.

Exit 2 returns `status` and a safe `message` without a partial answer.
Statuses are `invalid_request`, `unavailable`, `unsupported`, `permission_denied`,
`timeout`, `context_overflow`, `backend_error` or `invalid_output`. Never relax
validation or change models after failure. See [permissions](requirements.md#permissions).

## Extending the wrapper

Add one adapter to `ADAPTERS` with the same `(request, prompt, schema, deadline)`
contract. A null prompt requests capabilities. Validate the explicit model,
locality and effective context before passing data. Return raw text and observed
usage for shared validation, or raise `Failure` with a fixed safe message.
Test locality, denied access, timeouts, malformed data and limits offline,
then qualify the runtime separately. Keep runtime flags and transports inside
the adapter. See Ollama's [generation API](https://docs.ollama.com/api/generate)
and [structured output guide](https://docs.ollama.com/capabilities/structured-outputs).
