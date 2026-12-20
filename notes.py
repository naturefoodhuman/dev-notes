#!/usr/bin/env python3
"""dev-notes: a tiny, dependency-free command-line notes utility."""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_FILE = Path(__file__).with_name("notes.json")


def store_path() -> Path:
    override = os.environ.get("DEV_NOTES_FILE")
    return Path(override).expanduser() if override else DEFAULT_FILE


def load_notes(path: Path) -> list[dict]:
    if not path.exists():
        return []
    try:
        with path.open(encoding="utf-8") as fh:
            data = json.load(fh)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"error: {path} is not valid JSON: {exc}") from exc
    if not isinstance(data, list):
        raise SystemExit(f"error: {path} must contain a JSON list")
    return data


def save_notes(path: Path, notes: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=str(path.parent), prefix=".notes-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(notes, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        os.replace(tmp_name, path)
    finally:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)


def next_id(notes: list[dict]) -> int:
    return max((int(n.get("id", 0)) for n in notes), default=0) + 1


def format_note(note: dict) -> str:
    mark = "x" if note.get("done") else " "
    tag = f" #{note['tag']}" if note.get("tag") else ""
    return f"[{mark}] {note['id']:>3}  {note['text']}{tag}"


def cmd_add(args: argparse.Namespace) -> int:
    path = store_path()
    notes = load_notes(path)
    note = {
        "id": next_id(notes),
        "text": args.text.strip(),
        "tag": (args.tag or "").strip(),
        "done": False,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    if not note["text"]:
        raise SystemExit("error: note text cannot be empty")
    notes.append(note)
    save_notes(path, notes)
    print(f"added #{note['id']}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    notes = load_notes(store_path())
    if not args.all:
        notes = [n for n in notes if not n.get("done")]
    if not notes:
        print("no notes")
        return 0
    for note in notes:
        print(format_note(note))
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    needle = " ".join(args.query).strip().lower()
    if not needle:
        raise SystemExit("error: search query cannot be empty")
    notes = load_notes(store_path())
    matches = [
        n
        for n in notes
        if needle in (n.get("text") or "").lower()
        or needle in (n.get("tag") or "").lower()
    ]
    if not matches:
        print("no matches")
        return 1
    for note in matches:
        print(format_note(note))
    return 0


def find_note(notes: list[dict], note_id: int) -> dict:
    for note in notes:
        if int(note.get("id", -1)) == note_id:
            return note
    raise SystemExit(f"error: note #{note_id} not found")


def cmd_done(args: argparse.Namespace) -> int:
    path = store_path()
    notes = load_notes(path)
    find_note(notes, args.id)["done"] = True
    save_notes(path, notes)
    print(f"completed #{args.id}")
    return 0


def cmd_remove(args: argparse.Namespace) -> int:
    path = store_path()
    notes = load_notes(path)
    note = find_note(notes, args.id)
    notes.remove(note)
    save_notes(path, notes)
    print(f"removed #{args.id}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="A tiny local command-line notes utility."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="add a note")
    add.add_argument("text")
    add.add_argument("--tag", default="")
    add.set_defaults(func=cmd_add)

    listing = sub.add_parser("list", help="list open notes")
    listing.add_argument("--all", action="store_true", help="include completed notes")
    listing.set_defaults(func=cmd_list)

    search = sub.add_parser("search", help="search note text and tags")
    search.add_argument("query", nargs="+")
    search.set_defaults(func=cmd_search)

    done = sub.add_parser("done", help="mark a note as completed")
    done.add_argument("id", type=int)
    done.set_defaults(func=cmd_done)

    remove = sub.add_parser("remove", help="delete a note")
    remove.add_argument("id", type=int)
    remove.set_defaults(func=cmd_remove)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
