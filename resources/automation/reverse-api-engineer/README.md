# Reverse API Engineer

[한국어](README.ko.md) · [Source, authors and status](meta.json)

## What it is

Reverse API Engineer, or rae, is for websites without a public API. You browse the site, or an agent does it for you. rae follows the requests behind the pages, then an agent writes a client in the language you choose and tries it. It works with Claude Code, Codex and other agents, and it is under the MIT License.

## Why it is useful

An agent that opens a browser every day for the same data pays for that work every day. A generated client moves the cost to the first run. After that, most tasks need neither a browser nor a model.

The bundled skill is also a good example of a careful procedure. It checks for an earlier run, tests the setup without opening a browser, and tells the agent to read the generated code before running it.

## When to use it

Open it when you repeat the same lookup on a site that has no official API. If there is an official API, use that instead.

Check that the site's terms allow this kind of access. The default setup uses your own Chrome, with the accounts signed in there, so choose a test profile. rae hides the credentials it recognizes from the model in most setups, but the saved recording and the client's `.env` file keep the real values. The [browser guide](https://reverseapi.dev/docs/configuration/agent/) lists the exceptions.

## How it was checked

The README, the introduction, the browser guide and the bundled skill were read on 2026-12-30. The tool was not run. It was found through a [Korean video on trending GitHub projects](https://www.youtube.com/watch?v=MHJD9Sz4ouc).
