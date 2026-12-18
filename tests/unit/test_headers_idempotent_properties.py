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

"""Property-based test for the idempotence of fix in the license-header tool (tools/headers.py).
The generators live in `tests/unit/support/headers_strategies.py`. The example and edge-case
tests are in `test_headers.py`.
"""

from __future__ import annotations

from hypothesis import given, settings

from tests.unit.support.headers_strategies import bodies, h, shebangs, styles


@settings(max_examples=200)
@given(style=styles, shebang=shebangs, body=bodies)
def test_fix_is_idempotent(style: str, shebang: str, body: str) -> None:
    """Feature: license-headers, Property 2: Fix is idempotent
    For every style, shebang and body, with `x = shebang + body`, `fix(fix(x, style), style)`
    equals `fix(x, style)`. The same holds for `y = fix(x, style)` in place of `x`. The second
    fix leaves the content as it is and reports UNCHANGED.
    **Validates: Requirements 3.4**
    """
    x = shebang + body
    for content in (x, h.fix(x, style)[0]):
        once, _ = h.fix(content, style)
        twice, status = h.fix(once, style)
        assert twice == once
        assert status is h.FixStatus.UNCHANGED
