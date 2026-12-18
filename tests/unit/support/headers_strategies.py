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

"""Shared Hypothesis strategies for the license-header property tests (tools/headers.py).

The three property modules (`test_headers_properties.py` and its siblings for the idempotence
and altered-header properties) import their generators from here, so each property can live in
its own file. The strategies follow the "Generators for the properties" section of the
license-headers design:

- `styles`: the comment style, `hash` or `slash`.
- `shebangs`: empty, or `#!/bin/sh\\n`.
- `bodies`: text over letters, spaces, `#`, `/`, `*` and line feeds that is empty or ends in a
  line feed, with every Header_Marker filtered out.
- `mutated_headers(style)`: the Rendered_Header with one edit (replace, delete or insert a
  line, or change, insert or delete one character inside a line). Edits that leave the header
  unchanged or remove every Header_Marker are discarded.

`load_headers()` loads `tools/headers.py` by path, as `tests/unit/test_headers.py` does, because
`tools/` is not a package.
"""

from __future__ import annotations

import importlib.util
import string
import sys
from pathlib import Path
from types import ModuleType

from hypothesis import strategies as st

_REPO_ROOT = Path(__file__).resolve().parents[3]
_MODULE_NAME = "headers_properties_under_test"


def load_headers() -> ModuleType:
    """Load `tools/headers.py` once per process and return the module."""
    cached = sys.modules.get(_MODULE_NAME)
    if cached is not None:
        return cached
    spec = importlib.util.spec_from_file_location(_MODULE_NAME, _REPO_ROOT / "tools" / "headers.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[_MODULE_NAME] = module  # required for NamedTuple and enum resolution
    spec.loader.exec_module(module)
    return module


h = load_headers()

SHEBANG = "#!/bin/sh\n"

# The body alphabet has no "!", so a body never starts a `#!` line that would read as a shebang.
_BODY_LINE_ALPHABET = string.ascii_letters + " #/*"
_PRINTABLE_ASCII = st.characters(min_codepoint=32, max_codepoint=126)

styles: st.SearchStrategy[str] = st.sampled_from(["hash", "slash"])

shebangs: st.SearchStrategy[str] = st.sampled_from(["", SHEBANG])

# A body is a sequence of complete lines, so it is empty or ends in a line feed by construction.
bodies: st.SearchStrategy[str] = (
    st.lists(st.text(alphabet=_BODY_LINE_ALPHABET, max_size=40), max_size=10)
    .map(lambda lines: "".join(line + "\n" for line in lines))
    .filter(lambda body: not h.has_marker(body))
)

_generated_lines = st.text(alphabet=_PRINTABLE_ASCII, max_size=80)


@st.composite
def _edited_header(draw: st.DrawFn, style: str) -> str:
    """Apply one randomly chosen edit to the Rendered_Header of `style`."""
    lines = h.render(style).split("\n")[:-1]
    operation = draw(
        st.sampled_from(
            [
                "replace_line",
                "delete_line",
                "insert_line",
                "change_char",
                "insert_char",
                "delete_char",
            ]
        )
    )
    if operation == "insert_line":
        lines.insert(draw(st.integers(0, len(lines))), draw(_generated_lines))
    else:
        index = draw(st.integers(0, len(lines) - 1))
        line = lines[index]
        if operation == "replace_line":
            lines[index] = draw(_generated_lines)
        elif operation == "delete_line":
            del lines[index]
        elif operation == "insert_char":
            at = draw(st.integers(0, len(line)))
            lines[index] = line[:at] + draw(_PRINTABLE_ASCII) + line[at:]
        else:
            at = draw(st.integers(0, len(line) - 1))
            replacement = draw(_PRINTABLE_ASCII) if operation == "change_char" else ""
            lines[index] = line[:at] + replacement + line[at + 1 :]
    return "".join(line + "\n" for line in lines)


def mutated_headers(style: str) -> st.SearchStrategy[str]:
    """Return strategy for `style`'s Rendered_Header after one edit, ending in a line feed.

    An edit is discarded when it leaves the header unchanged, removes every Header_Marker, or
    only appends an empty line. The last case is still a valid header: followed by the single
    empty line that separates it from the body, `check` accepts it.
    """
    rendered = h.render(style)
    return _edited_header(style).filter(
        lambda mutated: (
            mutated != rendered and h.has_marker(mutated) and not h.check(mutated + "\n", style)
        )
    )


# A style together with a mutation of that style's Rendered_Header.
styled_mutations: st.SearchStrategy[tuple[str, str]] = styles.flatmap(
    lambda style: st.tuples(st.just(style), mutated_headers(style))
)
