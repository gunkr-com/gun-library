# Gun Library

[한국어](README.ko.md)

Gun Library is a collection of reference material on AI and software development, kept by one person in English and Korean. Each entry links to the original and explains in a few sentences what it is, why it is useful and when to use it.

- **Find something:** choose a [topic](#topics), open a [collection](collections/README.md), or [search from the command line](#search).
- **Add something:** follow the [contribution guide](CONTRIBUTING.md), or [suggest it in an issue](https://github.com/gunkr-com/gun-library/issues/new?template=suggest-resource.yml).

Version 0.1.0 opens with the structure in place and 0 resources. The [resource list](resources/README.md) always shows the current count.

## Topics

Every resource belongs to one topic.

| Topic | What belongs here |
| --- | --- |
| [AI Models](resources/ai-models/README.md) | Language, image, audio and video models, with their capabilities, limits and evaluations. |
| [AI Agents](resources/ai-agents/README.md) | Agents that plan and use tools, how they are designed, and how several of them work together. |
| [Skills](resources/skills/README.md) | Reusable instructions and procedures that teach an agent to do one kind of work. |
| [Plugins & MCP](resources/plugins-mcp/README.md) | Plugins, connectors and Model Context Protocol servers that link AI to other systems. |
| [Context & Memory](resources/context-memory/README.md) | Ways to choose what a model sees and to keep knowledge between sessions. |
| [Prompt Engineering](resources/prompt-engineering/README.md) | Ways to write, test and improve instructions for models. |
| [Development](resources/development/README.md) | Software development practice, including coding with AI, testing, review and architecture. |
| [Automation](resources/automation/README.md) | Workflows, scheduled jobs and scripts that run with little or no supervision. |
| [Voice & Audio](resources/voice-audio/README.md) | Speech recognition, speech synthesis, voice interfaces, music and sound. |
| [Knowledge Management](resources/knowledge-management/README.md) | Ways to take notes, organize documents and find them again. |
| [Research](resources/research/README.md) | Papers, benchmarks, datasets and research methods that do not fit a single other topic. |
| [Tools & Websites](resources/tools-websites/README.md) | Useful apps, services and websites that do not fit a single other topic. |
| [People & Channels](resources/people-channels/README.md) | People, newsletters, podcasts and channels that are worth following. |

## Types, tags and status

**Type** says what form a resource takes. Each resource has exactly one type from a fixed list: `article`, `paper`, `documentation`, `repository`, `skill`, `plugin`, `tool`, `model`, `website`, `video`, `course`, `review`, `person`, `channel`.

**Tags** say what a resource is about. A resource can have several, and anyone can introduce a new one in lowercase kebab-case, such as `long-context`. A type name cannot be used as a tag.

**Status** says how far a resource has been checked. The date next to it is the last time someone checked it.

| Status | Meaning |
| --- | --- |
| Listed (`listed`) | It has been saved but not read yet. |
| Read (`read`) | It has been read. |
| Tried (`tried`) | It has been used in practice. |
| Outdated (`outdated`) | It is no longer recommended. |

The full definitions are in [catalog/taxonomy.json](catalog/taxonomy.json).

## Command line

You need Python 3.9 or later. There is nothing else to install.

```sh
git clone https://github.com/gunkr-com/gun-library.git
cd gun-library
python3 scripts/library.py check
```

### Search

Search looks at titles, summaries, tags and authors in both languages. A resource must match every word.

```sh
python3 scripts/library.py search agent memory
python3 scripts/library.py search 에이전트
python3 scripts/library.py search --topic ai-agents --status tried
python3 scripts/library.py search memory --type article --json
```

While the library is empty, a search answers `0 resources found.`, or `[]` with `--json`.

### Other commands

| Command | What it does |
| --- | --- |
| `python3 scripts/library.py build` | It writes the lists and the index again from the resource files. |
| `python3 scripts/library.py check` | It reports every problem and changes nothing. |
| `python3 scripts/library.py check --online` | It also tries to open the original address of every resource. |
| `python3 scripts/library.py --help` | It lists all commands. |

The [contribution guide](CONTRIBUTING.md) explains the `new` and `new-collection` commands.

## For AI agents

Read [catalog/index.json](catalog/index.json) first. This one file holds everything needed to find a resource, so there is no need to walk through the folders.

- `topics`, `types` and `statuses` give each id with its name and meaning in both languages.
- `resources` lists every resource with its `id`, `topic`, `type`, `title`, `url`, `authors`, `tags`, `summary`, `status`, `last_checked` and `added`. `title` and `summary` have `en` and `ko`.
- `collections` lists every collection. Its `resources` field holds resource ids.
- `pages.en` and `pages.ko` are the paths of the notes, counted from the root of the repository.

Use `url` to cite the original. Look at `status` and `last_checked` before relying on a resource, and do not recommend one that is `outdated`. If `resources` is empty, the library has nothing to offer yet.

## Repository layout

| Path | Contents |
| --- | --- |
| [resources/](resources/README.md) | One folder per topic, and one folder per resource inside it |
| [collections/](collections/README.md) | Lists that gather resources for one purpose |
| [catalog/taxonomy.json](catalog/taxonomy.json) | Topics, types and statuses, edited by hand |
| [catalog/index.json](catalog/index.json) | The whole library in one file, written by `build` |
| [templates/](templates/) | Starting files for a new resource or collection |
| [scripts/library.py](scripts/library.py) | The command line tool |
| [tests/](tests/) | Tests for the tool |

A resource folder holds `meta.json` for the facts, `README.md` for the English note and `README.ko.md` for the Korean note. The [changelog](CHANGELOG.md) records changes to the library itself.

## Rights

This repository holds only short notes written for it, and links. The original works belong to the people who made them and are not copied here. The [MIT License](LICENSE) covers only the code and the notes in this repository.

If you made something listed here and want it removed or corrected, please [open an issue](https://github.com/gunkr-com/gun-library/issues/new).
