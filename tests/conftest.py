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

"""Test configuration shared across all unit tests.

Resets module-level boto3 client caches between tests so moto mocks bind
to a fresh client per test (avoids stale, real-AWS-region clients leaking
between mocked tests).
"""

from __future__ import annotations

import os

import pytest


@pytest.fixture(autouse=True)
def _aws_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Force well-defined credentials/region so boto3 never accidentally
    picks up the developer's real profile while a test is running."""
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    monkeypatch.setenv("AWS_SESSION_TOKEN", "testing")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-2")
    # Drop any region/stage env that could leak from the host shell.
    for var in ("CAIRN_REGION_CODE", "CAIRN_STAGE"):
        monkeypatch.delenv(var, raising=False)


@pytest.fixture(autouse=True)
def _reset_module_clients() -> None:
    """Reset cached boto3 clients in the libs that hold module-level singletons."""
    # observability.metrics
    import cairn_observability.metrics as _metrics

    _metrics._CLIENT = None
    # signing.timestamp_provider
    import cairn_signing.timestamp_provider as _ts

    _ts._SSM_CLIENT = None
    yield
    _metrics._CLIENT = None
    _ts._SSM_CLIENT = None


@pytest.fixture
def aws_region() -> str:
    return os.environ.get("AWS_DEFAULT_REGION", "us-east-2")
