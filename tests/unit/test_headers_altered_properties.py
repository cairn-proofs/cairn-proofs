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

"""Property-based test for altered headers in the license-header tool (tools/headers.py).

The generators live in `tests/unit/support/headers_strategies.py`. The example and edge-case
tests are in `test_headers.py`.
"""

from __future__ import annotations

from hypothesis import given, settings

from tests.unit.support.headers_strategies import bodies, h, styled_mutations


@settings(max_examples=200)
@given(styled_mutation=styled_mutations, body=bodies)
def test_altered_header_is_rejected_and_left_alone(
    styled_mutation: tuple[str, str], body: str
) -> None:
    """Feature: license-headers, Property 3: An altered header is rejected and left alone

    For every style, body and mutation of the Rendered_Header, with
    `z = mutation + "\\n" + body`, `check(z, style)` is false and `fix(z, style)` returns `z`
    unchanged with status ALTERED.

    **Validates: Requirements 1.2, 3.5**
    """
    style, mutation = styled_mutation
    z = mutation + "\n" + body
    assert not h.check(z, style)
    fixed, status = h.fix(z, style)
    assert fixed == z
    assert status is h.FixStatus.ALTERED
