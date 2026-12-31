# Gemini DemoLab

[한국어](README.ko.md) · [Source, authors and status](meta.json)

## What it is

DemoLab holds the skills that the Gemini team wrote for building its demo sites. `deep-research` splits a question among several agents. `research-visuals` turns the findings into charts and diagrams. `gemini-frontend-design` guides page design, and `nano-banana-parallax` builds pages with layered images that move as you scroll. They install in Claude Code, Codex, Cursor and Antigravity under the Apache License 2.0.

## Why it is useful

The skills are short enough to read and borrow from. The research skill gives each agent its own angle and a search limit, asks for primary sources, and stops waiting for a stalled agent. The design skill gives rules that can be checked, such as no more than three body text sizes, and it names habits that make pages look machine-made.

## When to use it

Open it when you write a skill for research or web design and want a concrete model, or when you build a page that presents research.

The skills were tuned for Gemini 4 models, and the image steps use Google's Nano Banana 3 model. The README says this is not an officially supported Google product.

## How it was checked

The README and the `deep-research` skill were read in full on 2026-12-30, along with the first part of the design skill. The skills were not run. The README's preference scores are the team's own and were not checked. It was found through a [Korean video on trending GitHub projects](https://www.youtube.com/watch?v=MHJD9Sz4ouc).
