# Obscura

[한국어](README.ko.md) · [Source, authors and status](meta.json)

## What it is

Obscura is a browser without a window, made for agents and data collection. It is a separate engine, not a modified Chrome. It runs JavaScript, returns a page as HTML, text or links, and accepts connections from existing Playwright and Puppeteer code. It also includes an MCP server. It is under the Apache License 2.0.

## Why it is useful

Many agents working at once can each need a browser, and Chrome uses a lot of memory. Obscura is a small download that needs neither Chrome nor Node.js, so it suits servers and parallel jobs. Cloudflare wrote that its Kitesurf browser [took its first inspiration from Obscura](https://blog.cloudflare.com/kitesurf/).

The maker of the video linked below opened 25 Wikipedia pages at once. Chrome used 5.6 GB of memory, and the build without rendering used less than 1 GB. The build that can take screenshots used about 4.6 GB and was much slower. The three were not connected in the same way, so treat these as rough figures.

## When to use it

Open it when you run many page reads in parallel, or need a browser on a server with little memory. For a site that needs your own signed-in browser or exact Chrome rendering, use Chrome. The README says that some CSS and web features still differ.

The standard download now includes rendering. The lighter one has `-no-render` in its name. There is also a `-stealth` build that hides automation, so check a site's terms before you collect data from it.

## How it was checked

The README, the MCP guide and Cloudflare's article were read on 2026-12-30. Obscura was not run, and the memory figures come from the [Korean video](https://www.youtube.com/watch?v=MHJD9Sz4ouc) through which it was found.
