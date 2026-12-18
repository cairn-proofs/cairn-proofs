#!/usr/bin/env python3
# Copyright 2026 Always August, LLC
# SPDX-License-Identifier: Apache-2.0
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Check and insert the license header of Always August, LLC in tracked source files.

`python tools/headers.py` checks every Owned_Source_File that `git ls-files` lists and exits
non-zero when one lacks the Rendered_Header. `--fix` inserts the header into files that carry
no Header_Marker. A file that carries a marker but not the exact header is never edited: the
tool names it so that a person can reconcile it.

The tool is dependency-free (stdlib only). It reads git output and file contents and makes no
network calls. Run it from the Check_Entry_Point (`uv run pytest`), never from a git hook.

Scope:
- `.py` and `.sh` files, and extension-less files that start with `#!`, use `#` comments.
- `.ts`, `.js`, `.mjs`, `.cjs`, `.go` and `.dfy` files use `//` comments.
- Files under an Excluded_Path (written by outside tools) are ignored.
- Files under a Third_Party_Path must not contain the first header line. The tool never edits them.
- `.git-blame-ignore-revs`, when present, may hold only empty lines, `#` comments and
  40-character lowercase hexadecimal SHAs.
"""

from __future__ import annotations

import argparse
import enum
import os
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import IO, Literal, NamedTuple

Style = Literal["hash", "slash"]

# The Public_Header_Text. Empty strings are empty header lines.
HEADER_TEXT: tuple[str, ...] = (
    "Copyright 2026 Always August, LLC",
    "SPDX-License-Identifier: Apache-2.0",
    "",
    'Licensed under the Apache License, Version 2.0 (the "License");',
    "you may not use this file except in compliance with the License.",
    "You may obtain a copy of the License at",
    "",
    "    http://www.apache.org/licenses/LICENSE-2.0",
    "",
    "Unless required by applicable law or agreed to in writing, software",
    'distributed under the License is distributed on an "AS IS" BASIS,',
    "WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.",
    "See the License for the specific language governing permissions and",
    "limitations under the License.",
)
COPYRIGHT_LINE = "Copyright 2026 Always August, LLC"

MARKERS: dict[Style, str] = {"hash": "#", "slash": "//"}
SLASH_EXT = frozenset({".ts", ".js", ".mjs", ".cjs", ".go", ".dfy"})
HASH_EXT = frozenset({".py", ".sh"})

# Path prefixes use "/" separators, as `git ls-files` prints them.
EXCLUDED_PATHS: tuple[str, ...] = (".claude/", ".kiro/", ".agents/", ".mise/")
THIRD_PARTY_PATHS: tuple[str, ...] = ("tools/semgrep/rules/",)

IGNORE_REVS_FILE = ".git-blame-ignore-revs"
MARKER_WINDOW = 1000
_HEX = frozenset("0123456789abcdef")


class Kind(enum.Enum):
    THIRD_PARTY = "third-party"
    EXCLUDED = "excluded"
    OWNED = "owned"
    OUT_OF_SCOPE = "out-of-scope"


class Classification(NamedTuple):
    kind: Kind
    style: Style | None = None


class FixStatus(enum.Enum):
    UNCHANGED = "unchanged"
    INSERTED = "inserted"
    ALTERED = "altered"


def render(style: Style) -> str:
    """Return the Header_Text as comment lines of `style`, each ending in a line feed."""
    marker = MARKERS[style]
    return "".join((f"{marker} {line}" if line else marker) + "\n" for line in HEADER_TEXT)


def split_shebang(content: str) -> tuple[str, str]:
    """Split a leading `#!` line from `content`. The shebang always ends in a line feed."""
    if not content.startswith("#!"):
        return "", content
    end = content.find("\n")
    if end == -1:
        return content + "\n", ""
    return content[: end + 1], content[end + 1 :]


def has_marker(content: str) -> bool:
    """Return True when the first 1000 bytes hold `copyright` or `spdx-license-identifier`."""
    head = content.encode("utf-8", "replace")[:MARKER_WINDOW].lower()
    return b"copyright" in head or b"spdx-license-identifier" in head


def check(content: str, style: Style) -> bool:
    """Return True when `content` starts, after any shebang, with the Rendered_Header."""
    _, rest = split_shebang(content)
    header = render(style)
    if not rest.startswith(header):
        return False
    after = rest[len(header) :]
    return after == "" or after.startswith("\n")


def fix(content: str, style: Style) -> tuple[str, FixStatus]:
    """Insert the Rendered_Header when `content` has no Header_Marker."""
    if check(content, style):
        return content, FixStatus.UNCHANGED
    if has_marker(content):
        return content, FixStatus.ALTERED
    shebang, rest = split_shebang(content)
    return shebang + render(style) + ("" if rest == "" else "\n" + rest), FixStatus.INSERTED


def classify(path: str, first_line: str = "") -> Classification:
    """Classify a repository-relative `path`. `first_line` matters only without an extension."""
    if any(path.startswith(prefix) for prefix in THIRD_PARTY_PATHS):
        return Classification(Kind.THIRD_PARTY)
    if any(path.startswith(prefix) for prefix in EXCLUDED_PATHS):
        return Classification(Kind.EXCLUDED)
    ext = os.path.splitext(path.rsplit("/", 1)[-1])[1]
    if ext in SLASH_EXT:
        return Classification(Kind.OWNED, "slash")
    if ext in HASH_EXT:
        return Classification(Kind.OWNED, "hash")
    if ext == "" and first_line.startswith("#!"):
        return Classification(Kind.OWNED, "hash")
    return Classification(Kind.OUT_OF_SCOPE)


def check_ignore_revs(content: str) -> list[tuple[int, str]]:
    """Return the (line number, text) of each invalid line of an Ignore_Revs_File."""
    bad = []
    for number, line in enumerate(content.splitlines(), start=1):
        if line == "" or line.startswith("#"):
            continue
        if len(line) == 40 and set(line) <= _HEX:
            continue
        bad.append((number, line))
    return bad


class Report:
    """What one run found. Each path list is in `git ls-files` order."""

    def __init__(self) -> None:
        self.missing: list[str] = []  # check mode: owned file without the exact header
        self.altered: list[str] = []  # fix mode: marker present, header not exact
        self.inserted: list[str] = []  # fix mode: header written
        self.third_party: list[str] = []  # third-party file that holds the Copyright_Line
        self.unreadable: list[str] = []  # file that could not be read or written
        self.bad_revs: list[tuple[int, str]] = []
        self.styles: set[Style] = set()  # styles of the files in `missing` and `altered`
        self.git_error: str | None = None

    @property
    def ok(self) -> bool:
        return not (
            self.missing
            or self.altered
            or self.third_party
            or self.unreadable
            or self.bad_revs
            or self.git_error
        )


def _first_line(data: bytes) -> str:
    return data.split(b"\n", 1)[0].decode("utf-8", "replace")


def _tracked_files(repo_root: Path) -> list[str]:
    # Fixed argv, no shell.
    proc = subprocess.run(
        ["git", "ls-files", "-z"],  # noqa: S607
        cwd=repo_root,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", "replace").strip()
        raise RuntimeError(detail or f"git ls-files exited with {proc.returncode}")
    return [p.decode("utf-8", "surrogateescape") for p in proc.stdout.split(b"\0") if p]


def scan(repo_root: Path, fix_mode: bool = False) -> Report:
    """Check, or in fix mode repair, the tracked files of `repo_root`."""
    report = Report()
    try:
        tracked = _tracked_files(repo_root)
    except (RuntimeError, OSError) as exc:
        report.git_error = str(exc)
        return report

    for rel in tracked:
        full = repo_root / rel
        if full.is_symlink() or full.is_dir():  # symlinks and submodules hold no source text
            continue
        in_scope = rel.startswith(THIRD_PARTY_PATHS) or not rel.startswith(EXCLUDED_PATHS)
        if not in_scope:
            continue
        try:
            data = full.read_bytes()
        except OSError:
            report.unreadable.append(rel)
            continue
        info = classify(rel, _first_line(data))
        content = data.decode("utf-8", "surrogateescape")

        if info.kind is Kind.THIRD_PARTY:
            if COPYRIGHT_LINE in content:
                report.third_party.append(rel)
        elif info.kind is Kind.OWNED and info.style is not None:
            if not fix_mode:
                if not check(content, info.style):
                    report.missing.append(rel)
                    report.styles.add(info.style)
                continue
            new_content, status = fix(content, info.style)
            if status is FixStatus.ALTERED:
                report.altered.append(rel)
                report.styles.add(info.style)
            elif status is FixStatus.INSERTED:
                try:
                    full.write_bytes(new_content.encode("utf-8", "surrogateescape"))
                except OSError:
                    report.unreadable.append(rel)
                else:
                    report.inserted.append(rel)

    revs = repo_root / IGNORE_REVS_FILE
    if revs.is_file():
        try:
            text = revs.read_bytes().decode("utf-8", "replace")
        except OSError:
            report.unreadable.append(IGNORE_REVS_FILE)
        else:
            report.bad_revs = check_ignore_revs(text)
    return report


def _print_group(err: IO[str], title: str, paths: Sequence[str]) -> None:
    if paths:
        print(title, file=err)
        for path in paths:
            print(path, file=err)


def run(
    repo_root: Path | str,
    fix_mode: bool = False,
    out: IO[str] | None = None,
    err: IO[str] | None = None,
) -> int:
    """Run the Header_Check (or the Header_Fixer). Return 0 on success and 1 on failure.

    Fixed files go to `out` (default stdout). Failures go to `err` (default stderr).
    """
    out = out if out is not None else sys.stdout
    err = err if err is not None else sys.stderr
    report = scan(Path(repo_root), fix_mode)

    for path in report.inserted:
        print(f"inserted header: {path}", file=out)
    if report.ok:
        return 0

    if report.git_error:
        print(f"git ls-files failed: {report.git_error}", file=err)
        return 1
    _print_group(err, "Files without the required license header:", report.missing)
    _print_group(
        err,
        "Files with a copyright or SPDX marker but not the required header (fix by hand):",
        report.altered,
    )
    _print_group(
        err,
        f"Third-party files that contain {COPYRIGHT_LINE!r} (remove the line):",
        report.third_party,
    )
    _print_group(err, "Files that could not be read or written:", report.unreadable)
    if report.bad_revs:
        print(
            f"Invalid lines in {IGNORE_REVS_FILE} (allowed: empty, '#' comment, 40 lowercase hex):",
            file=err,
        )
        for number, line in report.bad_revs:
            print(f"{IGNORE_REVS_FILE}:{number}: {line}", file=err)
    for style in ("hash", "slash"):
        if style in report.styles:
            print(f"\nRequired header, {MARKERS[style]} comments:\n", file=err)
            print(render(style), end="", file=err)
    return 1


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0] if __doc__ else None)
    parser.add_argument(
        "--fix",
        action="store_true",
        help="insert the header into owned files that have no copyright or SPDX marker",
    )
    args = parser.parse_args(argv)
    return run(Path(__file__).resolve().parents[1], fix_mode=args.fix)


if __name__ == "__main__":
    raise SystemExit(main())
