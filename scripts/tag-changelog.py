#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Adapted from loopwerk/tag-changelog (https://github.com/loopwerk/tag-changelog),
# Copyright (c) 2021 Loopwerk, licensed under the MIT License.
# See THIRD_PARTY_NOTICES.md for the full license notice.
"""Generate grouped release notes from Conventional Commits in a git range.

Output mimics loopwerk/tag-changelog's "changes" output (without header).
"""

import re
import subprocess
import sys
from collections import OrderedDict

TYPES = [
    (("feat", "feature"), "New Features"),
    (("fix", "bugfix"), "Bugfixes"),
    (("improvements", "enhancement"), "Improvements"),
    (("perf",), "Performance Improvements"),
    (("build", "ci"), "Build System"),
    (("refactor",), "Refactors"),
    (("doc", "docs"), "Documentation Changes"),
    (("test", "tests"), "Tests"),
    (("style",), "Code Style Changes"),
    (("chore",), "Chores"),
    (("other",), "Other Changes"),
]

HEADER_RE = re.compile(r"^([A-Za-z0-9_-]+)(?:\(([^)]*)\))?(!)?:\s+(.+)$")
FOOTER_RE = re.compile(r"^[A-Za-z][A-Za-z0-9-]*: ")
BREAKING_RE = re.compile(r"^BREAKING[ -]CHANGE:\s*(.*)$")


def type_order(commit_type):
    for index, (types, _) in enumerate(TYPES):
        if commit_type in types:
            return index
    return 999


def type_label(commit_type):
    for types, label in TYPES:
        if commit_type in types:
            return label
    return commit_type[:1].upper() + commit_type[1:]


def parse_commit(message):
    lines = message.splitlines()
    first = lines[0] if lines else ""
    match = HEADER_RE.match(first)

    if match:
        commit_type, scope, bang, subject = match.groups()
        commit_type = commit_type.lower()
        body_lines = lines[1:]
    else:
        commit_type = "other"
        scope = None
        bang = None
        subject = first
        body_lines = lines[1:]

    while body_lines and not body_lines[0].strip():
        body_lines.pop(0)

    notes = []
    index = 0
    while index < len(body_lines):
        breaking = BREAKING_RE.match(body_lines[index])
        if not breaking:
            index += 1
            continue

        note_lines = [breaking.group(1)]
        index += 1
        while index < len(body_lines):
            line = body_lines[index]
            if not line.strip() or FOOTER_RE.match(line):
                break
            note_lines.append(line.strip())
            index += 1
        notes.append("\n".join(note_lines).strip())

    if bang and not notes:
        notes.append(subject)

    return {
        "type": commit_type,
        "scope": scope,
        "subject": subject,
        "notes": notes,
    }


def git_commits(rev_range):
    output = subprocess.check_output(
        [
            "git",
            "log",
            "--reverse",
            "--no-merges",
            "--format=%H%x1f%B%x1e",
            rev_range,
        ],
        text=True,
    )

    commits = []
    for record in output.split("\x1e"):
        record = record.strip("\n")
        if not record:
            continue
        sha, message = record.split("\x1f", 1)
        commit = parse_commit(message)
        commit["sha"] = sha
        commits.append(commit)
    return commits


def render_notes(commits):
    groups = OrderedDict()
    for commit in commits:
        groups.setdefault(commit["type"], []).append(commit)

    ordered_types = sorted(groups.keys(), key=type_order)
    sections = []

    for commit_type in ordered_types:
        lines = [f"## {type_label(commit_type)}"]
        for commit in groups[commit_type]:
            scope = f"**{commit['scope']}:** " if commit["scope"] else ""
            lines.append(f"- {scope}{commit['subject']}")
        sections.append("\n".join(lines))

    breaking_notes = [
        note for commit in commits for note in commit["notes"]
    ]
    if breaking_notes:
        lines = ["## BREAKING CHANGES"]
        for note in breaking_notes:
            note_lines = note.split("\n")
            lines.append(f"- {note_lines[0]}")
            for line in note_lines[1:]:
                lines.append(f"  {line}" if line else "")
        sections.append("\n".join(lines))

    return "\n\n".join(sections)


def main():
    if len(sys.argv) != 2:
        print(f"usage: {sys.argv[0]} <git-range>", file=sys.stderr)
        return 1

    notes = render_notes(git_commits(sys.argv[1]))
    if notes:
        print(notes)
    return 0


if __name__ == "__main__":
    sys.exit(main())
