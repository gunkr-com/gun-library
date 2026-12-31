# cost-xray

[한국어](README.ko.md) · [Source, authors and status](meta.json)

## What it is

cost-xray records the requests that Claude Code and Codex send to their model providers. It splits each request into system prompt, tool schemas, MCP servers, tool results and conversation, then gives every part a token count and a cost. It runs on macOS and Linux under the MIT License.

## Why it is useful

Tools that read local logs can tell you what a session cost. They cannot show the tool descriptions that are added at request time, because those are not written to the log. cost-xray shows them, and it marks MCP servers that take up space without being called.

The total for a Claude request comes from the usage the provider reports. The split between parts is an estimate, because Claude's tokenizer is not public.

## When to use it

Open it when a session reaches its usage limit sooner than expected, or before you decide which MCP servers and skills to turn off.

Read the [installation reference](https://github.com/tigerless-labs/cost-xray/blob/master/docs/install.md) first. You choose Claude Code, Codex or both. The installer then adds a background service and a shell wrapper for each one you chose. Codex traffic also passes through a local certificate authority. The project says it redacts keys and cookies before saving, but the rest of each conversation stays on disk in `~/.cost-xray/`.

## How it was checked

The README and the installation reference were read on 2026-12-30. The tool was not installed, so the redaction and the figures were not tested. It was found through a [Korean video on trending GitHub projects](https://www.youtube.com/watch?v=MHJD9Sz4ouc).
