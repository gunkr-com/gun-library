# Transitions.dev

[한국어](README.ko.md) · [Source, authors and status](meta.json)

## What it is

Transitions.dev is a library of small interface movements, such as a menu opening, a number changing or a dialog closing. There were 66 when this was checked, and 51 of them were free. Each one is a self-contained snippet that respects the reduced-motion setting.

The repository also holds agent skills, a command that adds snippets to a project, and a scanner that scores the motion in a codebase.

## Why it is useful

All the snippets share one set of values for duration, easing and distance, so movements added at different times still match. The skills give an agent the same values, which is more precise than asking it to make a page feel smoother. The scan runs locally and needs no account.

## When to use it

Open it when a web app works but its state changes look abrupt, or when you want an agent to add motion under fixed rules.

Check the [license](https://github.com/Jakubantalik/transitions.dev/blob/main/LICENSE) first. You may use the snippets and skills in personal and commercial products, but you may not republish them as a competing library. The command-line tools are under the MIT License. The other 15 transitions and some fixes need a paid plan.

## How it was checked

The README, the license and the skills page were read on 2026-12-30. Nothing was installed. It was found through a [Korean video on trending GitHub projects](https://www.youtube.com/watch?v=MHJD9Sz4ouc).
