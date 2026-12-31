# Open Code Review

[한국어](README.ko.md) · [Source, authors and status](meta.json)

## What it is

Open Code Review reads a Git diff and writes review comments tied to lines. Fixed code decides which files to review, groups related files and matches rules to them. A model then reads each group and judges it. The tool is under the Apache License 2.0.

It has two modes. In native mode it calls a model that you configure. In delegation mode your own coding agent does the review, so no separate API key is needed.

## Why it is useful

It is a worked example of giving a model only the part that needs judgment. The README explains the problems this is meant to solve: skipped files, comments on the wrong line and results that change from run to run.

The [benchmark page](https://open-codereview.ai/benchmark/v1) also shows the cost of the approach. In version 1 with Claude Opus 4.6, 34% of its comments were real defects, against 7% for Claude Code. It found 20% of the known defects, against 29%. These are the project's own results with older versions, and the newer table no longer includes Claude Code.

## When to use it

Open it when you want a first automatic pass before a human review, or when you design an agent workflow and need to decide what to leave to ordinary code.

Do not expect the benchmark figures from delegation mode. The README says that mode does not run the full pipeline.

## How it was checked

The README, the delegation guide and both benchmark tables were read on 2026-12-30. The tool was not run. It was found through a [Korean video on trending GitHub projects](https://www.youtube.com/watch?v=MHJD9Sz4ouc). The video also says it uses about one ninth of the tokens, and the source of that figure was not found.
