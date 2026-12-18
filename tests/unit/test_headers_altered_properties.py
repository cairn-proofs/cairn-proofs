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
