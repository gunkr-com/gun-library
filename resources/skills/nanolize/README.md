# nanolize and Nano Code2Video

[한국어](README.ko.md) · [Source, authors and status](meta.json)

## What it is

The repository has three parts. `nano-coding` is a one-file skill for writing small, direct code. `nanolize` rewrites an existing repository in a separate worktree and checks that chosen behavior stays the same. `nano-code2video` is a skill for making videos with Blender, Three.js, Python and other tools, and a larger harness runs many agents on a GPU cluster. The code is under the Apache License 2.0.

## Why it is useful

The two skills work on their own, without the cluster. The coding skill gives an order to follow before writing anything new: drop what was not asked for, reuse what exists, then use built-in features. The video skill plans the shots in one table, so a scene can be changed and rendered again.

The project also publishes what its films cost. The Apollo 11 film of 3 minutes 52 seconds took 14,271 agent sessions and about $14,660 in model fees, before GPU time.

## When to use it

Open the coding skill when an agent writes more code than the task needs. Open the video skill when you want an animation that you can edit as code. Treat the harness as reading material unless you have a cluster and a budget.

Before you run `nanolize` on a real repository, read its notes on stopping a job. `nanolize stop` can also cancel other active jobs on the same machine.

## How it was checked

The README and the `nano-coding` skill were read on 2026-12-30, along with the first part of the video skill. Nothing was run. The project reports 53% lower cost with the video skill across 23 comparisons of its own, and this was not checked. It was found through a [Korean video on trending GitHub projects](https://www.youtube.com/watch?v=MHJD9Sz4ouc).
