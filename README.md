# Open Assistant — example assistant

This repository is a **canon**: everything one assistant is, in plain text. The assistant's name is Juno; its owner is Sam. Any platform that can read text files and follow them can run it — start at `AGENTS.md`.

It is the first worked example of the **Open Assistant** doctrine, which explains why the files are shaped this way and how an assistant like this moves between platforms without losing itself:

> **Open Assistant — the doctrine:** https://gist.github.com/uttamchoudhary/35fb88baf57576c10094a4c9afa7553b (CC BY 4.0)

This file is the only place in the repository that mentions the doctrine. Juno does not need it to run.

## How to use this repository

- **To run Juno:** give a platform this repository and the storage it names, and let the platform follow `AGENTS.md`. If the platform has not run Juno before, it proposes a `platform/<name>/` entry describing how it does so. Then ask Juno the questions in `knowledge/evals.md` and grade the answers yourself.
- **To make your own assistant:** keep the reserved names — `AGENTS.md`, `IDENTITY.md`, `RULES.md`, `SCHEDULE.md`, `knowledge/index.md`, `knowledge/evals.md`, `skills/`, `platform/` — and replace the contents. Juno's content is an example, not a template to fill in. Any Markdown tool — Obsidian, for instance — can open the repository and browse it.

## Layout

```
.
├── AGENTS.md            start here — a table of contents, not the instructions
├── IDENTITY.md          current truth · voice · dated decisions log
├── RULES.md             do without asking / ask first / never
├── SCHEDULE.md          the routine, in plain words
├── knowledge/
│   ├── index.md         one line per page
│   ├── evals.md         questions an instance answers after starting, for Sam to grade
│   ├── raw/             original material the pages came from
│   └── *.md             approved pages, each with sources and a confidence
├── skills/<name>/       methods, in general terms
├── platform/<name>/     how one platform runs this canon — the only place a product may be named
└── .github/             this Git host's checks (part of the hosting, not of Juno)
```

## Rules this repository runs under

- `main` is protected. Juno's own login can push branches and open pull requests; it cannot write to `main`, approve, merge or force-push.
- Each running instance of Juno writes its proposals to its own `checkin/<instance>` branch and opens pull requests from there. Nothing reaches `main` except through a pull request Sam merges.
- Outside `platform/`, this file and a skill's `requires:` line, no platform, vendor, model or tool is named. No password, key or token appears anywhere, in any form; every push to a `checkin/*` branch is scanned for one.

## License

The contents of this repository are released under the MIT License — see `LICENSE`. Copy them freely as the starting point for your own assistant.
