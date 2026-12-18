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

"""Regression guard: the archive-to-s3 handler keeps `Stage` on its EMF.

`@metrics.log_metrics` attaches `Stage=<STAGE env var>` to the serialized EMF
line. Modelled on `test_log_metrics_decorator_flushes_emf_to_stdout` in
`tests/unit/cairn_observability/test_metrics.py`, lifted to drive the real
handler so the invariant is pinned end-to-end.
"""

from __future__ import annotations

import json
from typing import Any

from tests.unit.cairn_lambda_archive_to_s3.conftest import (
    STAGE,
    BundleFixture,
    build_bundle,
    signed_event,
)


def _parse_emf(out: str) -> list[dict[str, Any]]:
    docs: list[dict[str, Any]] = []
    for line in out.splitlines():
        if "_aws" not in line:
            continue
        try:
            doc = json.loads(line)
        except json.JSONDecodeError:
            continue
        if "_aws" in doc:
            docs.append(doc)
    return docs


def _seed(handler: Any, bundle: BundleFixture) -> None:
    handler._test_fake_ecr.add_bundle(bundle)


def test_stage_default_dimension_on_emf_after_handler(
    reload_handler, lambda_context, capsys
) -> None:
    """The serialized EMF emitted after the handler runs carries
    `Stage=<env value>`."""
    handler = reload_handler
    bundle = build_bundle()
    _seed(handler, bundle)

    handler.lambda_handler(signed_event(bundle=bundle), lambda_context)

    docs = _parse_emf(capsys.readouterr().out)
    assert docs, "expected at least one EMF metric document"
    assert any(d.get("Stage") == STAGE for d in docs), (
        f"expected Stage={STAGE!r} on the EMF line; "
        f"saw Stage values {[d.get('Stage') for d in docs]!r}"
    )
