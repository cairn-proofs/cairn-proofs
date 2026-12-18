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

"""Example and edge-case tests for the license-header check (tools/headers.py).

Every test builds its own small fixture tree under `tmp_path`, turns it into a throwaway git
repository when the tool needs `git ls-files`, and drives `scan` or `run` against it. No test
reads the real repository, contacts the network or shares state, so the suite is safe under
`-n auto`. The Hypothesis property tests for the fix round trip, idempotence and altered
headers live in a separate module.

Each test names the requirements of the license-headers spec that it covers (for example
"Requirement 1.4") in its docstring or in a comment above it.
"""

from __future__ import annotations

import importlib.util
import io
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from types import ModuleType

import pytest

_REPO_ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location(
    "headers_under_test", _REPO_ROOT / "tools" / "headers.py"
)
assert _spec and _spec.loader
h: ModuleType = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = h  # required for NamedTuple and enum resolution
_spec.loader.exec_module(h)

HASH_HEADER: str = h.render("hash")
SLASH_HEADER: str = h.render("slash")
SHA = "0123456789abcdef0123456789abcdef01234567"

# --- fixture builders -----------------------------------------------------------------


@pytest.fixture(autouse=True)
def _clean_git_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep an outer git invocation (a hook, a worktree) from redirecting the fixture repos."""
    for var in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        monkeypatch.delenv(var, raising=False)


def write_tree(root: Path, files: Mapping[str, str | bytes]) -> None:
    """Write `files` (repository-relative path to content) under `root`."""
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode() if isinstance(content, str) else content)


def git(root: Path, *args: str) -> str:
    """Run git in `root` and return its stdout. A failure raises."""
    proc = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True)
    return proc.stdout


def make_repo(root: Path, files: Mapping[str, str | bytes]) -> Path:
    """Create a git repository at `root` that tracks `files`. Return `root`."""
    root.mkdir(parents=True, exist_ok=True)
    git(root, "init", "-q")
    write_tree(root, files)
    git(root, "add", "--all")
    return root


def snapshot(root: Path, paths: list[str]) -> dict[str, bytes]:
    """Return the bytes of each of `paths` under `root`."""
    return {rel: (root / rel).read_bytes() for rel in paths}


def run_check(root: Path, *, fix_mode: bool = False) -> tuple[int, str, str]:
    """Run the Header_Check (or Header_Fixer) and return (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    code = h.run(root, fix_mode=fix_mode, out=out, err=err)
    return code, out.getvalue(), err.getvalue()


# --- Requirement 1.4: text directly after the header -----------------------------------


@pytest.mark.parametrize("style", ["hash", "slash"])
def test_non_empty_line_directly_after_header_fails(style: str) -> None:
    """Requirement 1.4: the line after the Rendered_Header must be empty (or the file ends)."""
    header = h.render(style)
    assert h.check(header + "\nimport os\n", style)
    assert h.check(header, style)
    assert not h.check(header + "import os\n", style)
    assert not h.check(header + "x", style)


def test_non_empty_line_after_header_after_shebang_fails() -> None:
    """Requirement 1.4 with 1.3: the rule also holds when a Shebang_Line comes first."""
    shebang = "#!/bin/sh\n"
    assert h.check(shebang + HASH_HEADER + "\necho hi\n", "hash")
    assert not h.check(shebang + HASH_HEADER + "echo hi\n", "hash")


def test_header_run_names_file_with_text_directly_after_header(tmp_path: Path) -> None:
    """Requirement 1.4: the check names the file whose header has no empty line after it."""
    root = make_repo(
        tmp_path,
        {
            "good.py": HASH_HEADER + "\nx = 1\n",
            "glued.py": HASH_HEADER + "x = 1\n",
        },
    )
    code, _, err = run_check(root)
    assert code == 1
    assert "glued.py" in err.splitlines()
    assert "good.py" not in err.splitlines()


# --- Requirements 1.2, 1.5: failure output ----------------------------------------------


def test_failure_output_names_files_and_prints_each_style_in_use(tmp_path: Path) -> None:
    """Requirements 1.2 and 1.5: failing files are named, one header is printed per style."""
    root = make_repo(
        tmp_path,
        {
            "src/a.py": "x = 1\n",
            "web/b.ts": "export const b = 1;\n",
            "ok.go": SLASH_HEADER + "\npackage ok\n",
        },
    )
    code, _, err = run_check(root)
    assert code == 1
    named = err.splitlines()
    assert "src/a.py" in named
    assert "web/b.ts" in named
    assert "ok.go" not in named
    assert HASH_HEADER in err
    assert SLASH_HEADER in err


def test_failure_output_prints_only_styles_of_failing_files(tmp_path: Path) -> None:
    """Requirement 1.5: a style that no failing file uses is not printed."""
    root = make_repo(
        tmp_path,
        {"src/a.py": "x = 1\n", "ok.ts": SLASH_HEADER + "\nexport {};\n"},
    )
    code, _, err = run_check(root)
    assert code == 1
    assert HASH_HEADER in err
    assert SLASH_HEADER not in err


def test_file_with_wrong_header_is_named(tmp_path: Path) -> None:
    """Requirement 1.2: a file whose header differs from the Rendered_Header fails the check."""
    wrong = HASH_HEADER.replace("2026", "2025")
    root = make_repo(tmp_path, {"old.py": wrong + "\nx = 1\n"})
    code, _, err = run_check(root)
    assert code == 1
    assert "old.py" in err.splitlines()


def test_passing_tree_exits_zero_and_prints_nothing(tmp_path: Path) -> None:
    """Requirement 1.1: a tree whose owned files all carry the header passes."""
    root = make_repo(
        tmp_path,
        {
            "a.py": HASH_HEADER + "\nx = 1\n",
            "b.ts": SLASH_HEADER,
            "bin/run": "#!/bin/sh\n" + HASH_HEADER + "\necho hi\n",
        },
    )
    assert run_check(root) == (0, "", "")


# --- Requirements 2.1, 2.2: classification ----------------------------------------------


@pytest.mark.parametrize("ext", [".ts", ".js", ".mjs", ".cjs", ".go", ".dfy"])
def test_slash_extensions_use_slash_style(ext: str) -> None:
    """Requirement 2.1: each slash extension is an Owned_Source_File with `//` comments."""
    assert h.classify(f"src/file{ext}") == h.Classification(h.Kind.OWNED, "slash")


@pytest.mark.parametrize("ext", [".py", ".sh"])
def test_hash_extensions_use_hash_style(ext: str) -> None:
    """Requirement 2.2: each hash extension is an Owned_Source_File with `#` comments."""
    assert h.classify(f"src/file{ext}") == h.Classification(h.Kind.OWNED, "hash")


def test_extension_sets_match_the_spec() -> None:
    """Requirements 2.1 and 2.2: no extension is added or dropped without a spec change."""
    assert frozenset({".ts", ".js", ".mjs", ".cjs", ".go", ".dfy"}) == h.SLASH_EXT
    assert frozenset({".py", ".sh"}) == h.HASH_EXT


def test_extensionless_shebang_file_is_hash_owned() -> None:
    """Requirement 2.2: an extension-less file that starts with `#!` uses `#` comments."""
    assert h.classify("hooks/pre-commit", "#!/bin/sh") == h.Classification(h.Kind.OWNED, "hash")
    assert h.classify("bin/tool", "#!/usr/bin/env python3") == h.Classification(
        h.Kind.OWNED, "hash"
    )


def test_extensionless_file_without_shebang_is_out_of_scope() -> None:
    """Requirement 2.2: an extension-less file without `#!` is not an Owned_Source_File."""
    assert h.classify("Makefile", "all:") == h.Classification(h.Kind.OUT_OF_SCOPE)
    assert h.classify("bin/tool", "") == h.Classification(h.Kind.OUT_OF_SCOPE)
    # A dot in a directory name is not an extension of the file.
    assert h.classify("a.d/tool", "echo hi") == h.Classification(h.Kind.OUT_OF_SCOPE)
    assert h.classify("a.d/tool", "#!/bin/sh") == h.Classification(h.Kind.OWNED, "hash")


@pytest.mark.parametrize("path", ["README.md", "config.json", "data/x.yml", "doc.txt"])
def test_other_extensions_are_out_of_scope(path: str) -> None:
    """Requirements 2.1 and 2.2: a file type outside both extension sets is ignored."""
    assert h.classify(path, "#!/bin/sh") == h.Classification(h.Kind.OUT_OF_SCOPE)


@pytest.mark.parametrize(
    "path",
    [
        ".claude/agents/x.py",
        ".kiro/hooks/pre-commit",
        ".agents/skills/y.ts",
        ".mise/z.sh",
    ],
)
def test_excluded_path_file_is_excluded(path: str) -> None:
    """Requirement 2: a file under an Excluded_Path is excluded, whatever its extension."""
    assert h.classify(path, "#!/bin/sh") == h.Classification(h.Kind.EXCLUDED)


@pytest.mark.parametrize(
    "path",
    ["tools/semgrep/rules/rule.py", "tools/semgrep/rules/sub/rule.yml", "tools/semgrep/rules/x"],
)
def test_semgrep_rules_file_is_third_party(path: str) -> None:
    """Requirement 2.3: the vendored Semgrep rules are a Third_Party_Path."""
    assert h.classify(path, "#!/bin/sh") == h.Classification(h.Kind.THIRD_PARTY)


def test_path_prefix_must_match_a_whole_directory() -> None:
    """A sibling directory that merely shares a prefix text is owned, not third-party."""
    assert h.classify("tools/semgrep/rules.py") == h.Classification(h.Kind.OWNED, "hash")
    assert h.classify("tools/semgrep/rules-extra/a.py") == h.Classification(h.Kind.OWNED, "hash")
    assert h.classify(".claudex/a.py") == h.Classification(h.Kind.OWNED, "hash")


# --- Requirement 2.3: copyright line in third-party files -------------------------------


def test_third_party_file_with_copyright_line_fails(tmp_path: Path) -> None:
    """Requirement 2.3: a Third_Party_Path file that holds the Copyright_Line fails and is named."""
    root = make_repo(
        tmp_path,
        {
            "tools/semgrep/rules/claimed.py": f"# {h.COPYRIGHT_LINE}\nx = 1\n",
            "tools/semgrep/rules/clean.yml": "rules: []\n",
            "tools/semgrep/rules/other.py": "# Copyright 2019 Upstream Authors\nx = 1\n",
        },
    )
    code, _, err = run_check(root)
    assert code == 1
    named = err.splitlines()
    assert "tools/semgrep/rules/claimed.py" in named
    assert "tools/semgrep/rules/clean.yml" not in named
    assert "tools/semgrep/rules/other.py" not in named


def test_third_party_files_without_copyright_line_pass(tmp_path: Path) -> None:
    """Requirement 2.3: third-party files need no header, and another holder's line is fine."""
    root = make_repo(
        tmp_path,
        {
            "tools/semgrep/rules/clean.yml": "rules: []\n",
            "tools/semgrep/rules/other.py": "# Copyright 2019 Upstream Authors\nx = 1\n",
        },
    )
    assert run_check(root) == (0, "", "")


# --- Requirements 3.1, 3.6: fix mode ----------------------------------------------------

_FIX_OWNED = {
    "src/a.py": "x = 1\n",
    "src/empty.py": "",
    "web/b.ts": "export const b = 1;\n",
    "bin/run.sh": "#!/bin/sh\necho hi\n",
    "bin/tool": "#!/usr/bin/env python3\nprint(1)\n",
}
_FIX_UNTOUCHED = {
    ".claude/agents/x.py": "print('x')\n",
    ".kiro/hooks/pre-commit": "#!/bin/sh\necho hook\n",
    ".agents/skills/y.ts": "export {};\n",
    ".mise/z.sh": "echo z\n",
    "tools/semgrep/rules/rule.py": "print(1)\n",
    "tools/semgrep/rules/rule.yml": "rules: []\n",
    "tools/semgrep/rules/up.py": "# Copyright 2019 Upstream Authors\nx = 1\n",
    "README.md": "# Readme\n",
    "data/notes": "no header here\n",
}


def test_fix_mode_inserts_into_owned_files_and_skips_the_rest(tmp_path: Path) -> None:
    """Requirements 3.1 and 3.6: owned files gain the header, other files stay byte-identical."""
    root = make_repo(tmp_path, {**_FIX_OWNED, **_FIX_UNTOUCHED})
    before = snapshot(root, list(_FIX_UNTOUCHED))

    code, out, err = run_check(root, fix_mode=True)

    assert (code, err) == (0, "")
    assert snapshot(root, list(_FIX_UNTOUCHED)) == before
    assert sorted(line.removeprefix("inserted header: ") for line in out.splitlines()) == sorted(
        _FIX_OWNED
    )
    assert (root / "src/a.py").read_text() == HASH_HEADER + "\nx = 1\n"
    assert (root / "src/empty.py").read_text() == HASH_HEADER
    assert (root / "web/b.ts").read_text() == SLASH_HEADER + "\nexport const b = 1;\n"
    # The Shebang_Line stays first and the rest of the file is kept.
    assert (root / "bin/run.sh").read_text() == "#!/bin/sh\n" + HASH_HEADER + "\necho hi\n"
    assert (root / "bin/tool").read_text() == (
        "#!/usr/bin/env python3\n" + HASH_HEADER + "\nprint(1)\n"
    )


def test_check_passes_after_fix_mode(tmp_path: Path) -> None:
    """Requirement 3.2: the Header_Check passes on a tree that the Header_Fixer has changed."""
    root = make_repo(tmp_path, {**_FIX_OWNED, **_FIX_UNTOUCHED})
    assert run_check(root, fix_mode=True)[0] == 0
    assert run_check(root) == (0, "", "")


def test_fix_mode_never_edits_third_party_file_with_copyright_line(tmp_path: Path) -> None:
    """Requirement 3.6: the Header_Fixer reports a claimed third-party file and leaves it alone."""
    claimed = f"# {h.COPYRIGHT_LINE}\nx = 1\n"
    root = make_repo(tmp_path, {"tools/semgrep/rules/claimed.py": claimed})
    code, _, err = run_check(root, fix_mode=True)
    assert code == 1
    assert "tools/semgrep/rules/claimed.py" in err.splitlines()
    assert (root / "tools/semgrep/rules/claimed.py").read_text() == claimed


# --- Requirement 2.4: untracked and git-ignored files -----------------------------------


def test_untracked_and_ignored_files_do_not_change_a_passing_result(tmp_path: Path) -> None:
    """Requirement 2.4: files that git does not track are not checked."""
    root = make_repo(
        tmp_path,
        {
            ".gitignore": "ignored.py\nbuild/\n",
            "a.py": HASH_HEADER + "\nx = 1\n",
        },
    )
    before = h.scan(root)
    assert before.ok

    write_tree(
        root,
        {
            "untracked.py": "x = 1\n",
            "untracked.ts": "export {};\n",
            "ignored.py": "x = 1\n",
            "build/gen.ts": "export {};\n",
            "tools/semgrep/rules/untracked.py": f"# {h.COPYRIGHT_LINE}\n",
        },
    )
    assert git(root, "check-ignore", "ignored.py", "build/gen.ts").split() == [
        "ignored.py",
        "build/gen.ts",
    ]
    assert "untracked.py" in git(root, "ls-files", "--others", "--exclude-standard")

    after = h.scan(root)
    assert after.ok
    assert vars(after) == vars(before)
    assert run_check(root) == (0, "", "")


def test_untracked_and_ignored_files_do_not_change_a_failing_result(tmp_path: Path) -> None:
    """Requirement 2.4: the failure report is the same with and without untracked files."""
    root = make_repo(
        tmp_path,
        {".gitignore": "ignored.py\n", "missing.py": "x = 1\n"},
    )
    before = run_check(root)
    assert before[0] == 1

    write_tree(root, {"untracked.py": "x = 1\n", "ignored.py": "x = 1\n"})

    assert run_check(root) == before


def test_fix_mode_leaves_untracked_and_ignored_files_alone(tmp_path: Path) -> None:
    """Requirement 2.4 with 3.1: the Header_Fixer inserts only into tracked files."""
    root = make_repo(tmp_path, {".gitignore": "ignored.py\n", "tracked.py": "x = 1\n"})
    write_tree(root, {"untracked.py": "x = 1\n", "ignored.py": "x = 1\n"})

    assert run_check(root, fix_mode=True)[0] == 0

    assert (root / "tracked.py").read_text() == HASH_HEADER + "\nx = 1\n"
    assert (root / "untracked.py").read_text() == "x = 1\n"
    assert (root / "ignored.py").read_text() == "x = 1\n"


# --- Requirement 8.3: Ignore_Revs_File --------------------------------------------------

_PASSING_REVS = f"# Insert the license headers (#42)\n\n{SHA}\n# A second commit\n\n{SHA[::-1]}\n"


def _repo_with_revs(root: Path, revs: str) -> Path:
    return make_repo(root, {"a.py": HASH_HEADER + "\nx = 1\n", h.IGNORE_REVS_FILE: revs})


def test_ignore_revs_with_comments_empty_lines_and_full_shas_passes(tmp_path: Path) -> None:
    """Requirement 8.3: comments, empty lines and 40-character lowercase SHAs are valid."""
    root = _repo_with_revs(tmp_path, _PASSING_REVS)
    assert run_check(root) == (0, "", "")


@pytest.mark.parametrize(
    ("bad_line", "reason"),
    [
        (SHA[:7], "short SHA"),
        (SHA[:39], "39-character SHA"),
        (SHA + "0", "41-character SHA"),
        (SHA.upper(), "uppercase SHA"),
        ("not-a-sha", "stray word"),
        (f"{SHA} # trailing comment", "SHA with a trailing comment"),
        (f" {SHA}", "SHA with a leading space"),
    ],
)
def test_ignore_revs_with_an_invalid_line_fails_and_names_it(
    tmp_path: Path, bad_line: str, reason: str
) -> None:
    """Requirement 8.3: any line that is not empty, a `#` comment or a full SHA fails."""
    revs = f"# header comment\n{SHA}\n{bad_line}\n"
    root = _repo_with_revs(tmp_path, revs)

    code, _, err = run_check(root)

    assert code == 1, reason
    assert f"{h.IGNORE_REVS_FILE}:3: {bad_line}" in err.splitlines(), reason
    assert f"{h.IGNORE_REVS_FILE}:2:" not in err, reason


def test_ignore_revs_reports_every_invalid_line(tmp_path: Path) -> None:
    """Requirement 8.3: the check names each invalid line, not only the first."""
    root = _repo_with_revs(tmp_path, f"abc1234\n{SHA}\nstray\n")
    code, _, err = run_check(root)
    assert code == 1
    assert f"{h.IGNORE_REVS_FILE}:1: abc1234" in err
    assert f"{h.IGNORE_REVS_FILE}:3: stray" in err


def test_missing_ignore_revs_file_is_not_an_error(tmp_path: Path) -> None:
    """Requirement 8.3 applies only when the Ignore_Revs_File exists."""
    root = make_repo(tmp_path, {"a.py": HASH_HEADER + "\nx = 1\n"})
    assert run_check(root) == (0, "", "")


# --- Requirement 7.1: the repository itself ---------------------------------------------
def test_repository_headers() -> None:
    """Requirement 7.1: `uv run pytest` runs the Header_Check against this repository.

    This test reads the real repository on purpose. It is the enforcement step of the
    license-headers spec, and the only test in this module that does not use a fixture tree.
    """
    code, out, err = run_check(_REPO_ROOT)
    assert code == 0, f"{out}{err}"
