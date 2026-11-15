---
name: toon-encoding
description: Encode JSON as TOON for LLM prompts, tool output, and context files when the data is uniform enough for the saving to be real.
---

# TOON Encoding

## What it is

Token-Oriented Object Notation: a lossless encoding of the JSON data model, built as input for a
model rather than for a program. Indentation replaces braces, and arrays of uniform objects collapse
into a CSV-style table with a declared length and field list:

```toon
forecast[3]{day,temp{min,max},condition,rainChance}:
  Mon,8,15,rain,80
  Tue,7,14,cloudy,40
  Wed,9,17,sunny,10
```

The same weather payload is ~104 tokens as JSON and ~67 as TOON, at equal retrieval accuracy.
Spec: <https://github.com/toon-format/spec>. Docs: <https://toonformat.dev>.

## When it wins

The sweet spot is uniform data: arrays of objects with identical fields, or keyed maps whose values
are uniform objects (config maps, records by ID, feature flags). Fields can be primitives or uniform
nested objects, which fold into the header as a nested group (`temp{min,max}` above).

Do not guess at the shape. Measure it:

```bash
toon data.json --stats
```

When it loses, and JSON is the right answer:

- Deeply nested or non-uniform data (tabular eligibility near 0%). Compact JSON is shorter and more accurate.
- Semi-uniform data (~40-60% eligible). Savings shrink to noise, so stay on JSON if the pipeline already speaks it.
- Purely tabular data. CSV is still smaller, and TOON's 5-10% overhead buys declared lengths and field lists, which is a reliability trade rather than a size one.
- Data a program or a JSON-only API must parse. Encode a copy for the prompt, keep the original as JSON.
- Latency-bound local or quantized models. Measure time to first token on the actual setup before assuming.

## Installed here

- `toon` CLI v4.1.1, the reference implementation, from `npm i -g @toon-format/cli`. This is the one to use.
- Python: `toon-python`, the official SDK, published on PyPI as 1.0.0rc1 and importing as `toon` (`toon.dumps` / `toon.loads`). Not installed system-wide, so pin it per run: `uv run --with toon-python script.py`.
- The community Rust-backed port `toons` (PyPI 0.9.0) is not a safe default here. Import only resolves under mise Python 3.14.2, which holds 0.8.0, while the active interpreter is 3.14.7.

```bash
toon data.json                     # encode to stdout (auto-detected)
toon data.json -o data.toon        # encode to a file
toon data.toon                     # decode back to JSON
cat data.json | toon               # read stdin
toon data.json --stats             # token comparison, run this before committing
toon data.json --delimiter '\t'    # tab-delimited rows, fewer tokens again
```

Decode is strict by default (length and field-count validation); `--no-strict` tolerates malformed input.

## Handing it to a model

- Fence it as ` ```toon `, never ` ```json `. The header (`[N]` length plus `{fields}` list) is what teaches the model to read the rows, so leave it on.
- When asking a model to emit TOON, show the header template you expect back.
- Full-line `#` comments are stripped on decode, so annotate prompt data freely.
- For MCP tool output that is JSON-heavy, Tooner (<https://github.com/chaindead/tooner>) is a Go proxy that rewrites responses to TOON; wrap a server with it only if the measured saving justifies one more process in the path.

## Reject

- The official Python SDK `toon_format` on PyPI. Beta and stubbed, `encode()` raises `NotImplementedError`. Use `toon-python`, which imports as `toon`, instead.
- Encoding to hit a quota rather than to fit the shape. Deeply nested config blobs are the classic own goal.
- Hand-rolling TOON inside a template string when the CLI or an SDK is one call away.
- Re-encoding data that only a program will ever read.

## Checks

- Is there a tabular array or uniform keyed map in this payload? If not, JSON is the answer.
- Did `--stats` show a real saving before the data went into the prompt?
- Does it round-trip? `toon data.toon | jq -S .` against `jq -S . data.json`.
- Is the fence `toon`, and is the header intact?

## Pattern

Acceptable: 200 uniform records heading into a prompt get `toon records.json --stats`, and the output is pasted inside a ` ```toon ` fence.

Unacceptable: a four-key nested config object re-encoded because "TOON is smaller", no measurement taken, fence labelled `json`.

Worked example, verified on this machine:

```bash
$ toon toon-demo.json --stats
location:
  city: Wellington
  country: NZ
  units: metric
alerts[2]: wind,rain
forecast[3]{day,temp{min,max},condition,rainChance}:
  Mon,8,15,rain,80
  Tue,7,14,cloudy,40
  Wed,9,17,sunny,10
● Token estimates: ~104 (JSON) → ~67 (TOON)
✔ Saved ~37 tokens (-35.6%)
```
