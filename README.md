# dev-notes

A tiny command-line notes utility for personal software-development notes. It is intentionally small and dependency-free: one Python file, one local JSON file, and a handful of commands.

This repository is a personal sandbox for everyday development work, including an AI-assisted coding workflow.

## Features

- Add short notes with an optional tag
- List open notes, or all notes including completed ones
- Search note text and tags
- Mark notes as done
- Remove notes
- Store everything locally in a JSON file; no network access and no telemetry

## Requirements

- Python 3.9 or newer
- Standard library only

## Usage

```bash
python3 notes.py add "Read about functools.lru_cache" --tag python
python3 notes.py add "Refactor the JSON loader" --tag refactor
python3 notes.py list
python3 notes.py list --all
python3 notes.py search cache
python3 notes.py done 1
python3 notes.py remove 2
```

Notes are saved to `notes.json` next to the script by default. Set `DEV_NOTES_FILE` to use a different path:

```bash
DEV_NOTES_FILE=/tmp/dev-notes.json python3 notes.py add "Scratch note"
```

## Project layout

- `notes.py` — single-file command-line utility
- `.gitignore` — ignores local note data and Python caches

## Development workflow and scope

This is a single-developer, personal-use project. AI coding assistants, including Anthropic Claude models accessed through Amazon Bedrock, may be used to help draft code, suggest reviews and refactors, debug issues, write tests, and edit documentation. Suggestions are reviewed and exercised locally before being kept.

- **Intended users:** the repository owner only (personal, internal use).
- **Inputs:** source code and documentation from this project, plus public technical references; no customer data, third-party personal data, or confidential information.
- **Boundaries:** no resale of model access, no public proxy, and no sharing of API access with third parties.
- **Volume:** low-volume, single-developer usage.

## Data

All notes are stored locally. The repository does not contain personal data, credentials, or API keys.
