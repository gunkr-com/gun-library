# agent-memory

[한국어](README.ko.md) · [Source, authors and status](meta.json)

## What it is

agent-memory keeps what agents learn as Markdown files in one folder. Hooks save new memories when a session ends, and a separate cleanup pass merges them later. A local search index finds them again, and you can delete and rebuild that index without losing anything. It is under the MIT License.

## Why it is useful

Claude Code and Codex do not read each other's memory. With one shared store, a decision made in one agent is available in the other, together with its reason.

The design is worth reading even if you do not install it. Search returns a one-line summary and a file path instead of pasting text, so the agent opens only what it needs. The unattended cleanup can add and update memories, but a deletion waits for your approval.

## When to use it

Open it when you move between coding agents and keep explaining the same background, or when you design a memory system of your own.

There was no packaged release when this was checked, so you install it from a checkout with Python 3.12 or later and uv. Setup changes the settings and hooks of the agents you choose. Saving memories runs your agent in the background, which uses its allowance.

## How it was checked

The README was read on 2026-12-30. The tool was not installed. The project's own test covers 120 episodes with a shortened history, and it says the scores cannot be compared with published ones. It was found through a [Korean video on trending GitHub projects](https://www.youtube.com/watch?v=MHJD9Sz4ouc).
