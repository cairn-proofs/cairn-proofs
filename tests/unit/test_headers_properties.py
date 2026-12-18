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

"""Property-based test for the fix round trip of the license-header tool (tools/headers.py).

The generators live in `tests/unit/support/headers_strategies.py`. The example and edge-case
tests are in `test_headers.py`.
"""

from __future__ import annotations

from hypothesis import given, settings

from tests.unit.support.headers_strategies import bodies, h, shebangs, styles


@settings(max_examples=200)
@given(style=styles, shebang=shebangs, body=bodies)
def test_fix_round_trip(style: str, shebang: str, body: str) -> None:
    """Feature: license-headers, Property 1: Fix round trip

    For every style, shebang and body, with `x = shebang + body` and `y = fix(x, style)`,
    `check(y, style)` is true. Removing the Rendered_Header and the single empty line after it
    from `y` returns `x` byte for byte, with the shebang still first. When the body is empty,
    `y` has no empty line after the header.

    **Validates: Requirements 1.1, 1.3, 3.2, 3.3**
    """
    x = shebang + body
    y, status = h.fix(x, style)
    header = h.render(style)

    assert status is h.FixStatus.INSERTED
    assert h.check(y, style)

    # The shebang stays first, and the header follows it directly.
    assert y.startswith(shebang)
    after_shebang = y[len(shebang) :]
    assert after_shebang.startswith(header)

    after_header = after_shebang[len(header) :]
    if body == "":
        assert after_header == ""
    else:
        assert after_header.startswith("\n")
        after_header = after_header[1:]

    assert shebang + after_header == x
