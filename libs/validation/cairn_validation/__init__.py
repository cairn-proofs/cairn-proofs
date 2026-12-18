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

"""Bundle validation library for the Cairn Provenance_System.

Implements [INGEST-017.07] (bundle validation completeness, criteria a-e), the
[PIPELINE-013] uniform org + tenant + project cross-check, and [PIPELINE-010.01]
(authenticated push principal capture).
"""

from cairn_validation.bundle import (
    BundleValidationError,
    validate_bundle,
    validate_claim,
)
from cairn_validation.crosscheck import (
    crosscheck_identity,
)
from cairn_validation.principal import (
    AuthenticatedPushPrincipal,
    extract_authenticated_push_principal,
)

__all__ = [
    "AuthenticatedPushPrincipal",
    "BundleValidationError",
    "crosscheck_identity",
    "extract_authenticated_push_principal",
    "validate_bundle",
    "validate_claim",
]
