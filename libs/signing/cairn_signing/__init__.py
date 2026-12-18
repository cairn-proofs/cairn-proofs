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

"""Notation + AWS Signer integration for the Cairn Provenance_System.

Thin wrapper around the Notation CLI binary (provided by the Notation Lambda
layer). Reads the TimestampProvider strategy from SSM Parameter
Store (`system-clock` is built; `rfc3161` is a recognized but unsupported
value) and exposes a single `sign_artifact` entrypoint that invokes Notation
with the AWS Signer plugin against the `artifact-pipeline-signing` profile.
"""

from cairn_signing.notation import (
    NotationCommandError,
    SignArtifactResult,
    sign_artifact,
    sign_off,
    verify_artifact,
)
from cairn_signing.profile import (
    PIPELINE_PROFILE_NAME,
    REVIEWER_PROFILE_NAME,
    SigningProfile,
)
from cairn_signing.status import (
    KNOWN_SIGNING_PROFILE_NAMES,
    AggregatedSignatureStatus,
    BundleTrust,
    BundleTrustVerdict,
    SignatureDetail,
    SignatureResult,
    SignatureRole,
    SignatureStatus,
    SigningStatus,
    aggregate_status,
    bundle_trust_from_projection,
    classify_bundle_trust,
)
from cairn_signing.timestamp_provider import (
    TimestampProvider,
    read_timestamp_provider_from_ssm,
)

__all__ = [
    "KNOWN_SIGNING_PROFILE_NAMES",
    "PIPELINE_PROFILE_NAME",
    "REVIEWER_PROFILE_NAME",
    "AggregatedSignatureStatus",
    "BundleTrust",
    "BundleTrustVerdict",
    "NotationCommandError",
    "SignArtifactResult",
    "SignatureDetail",
    "SignatureResult",
    "SignatureRole",
    "SignatureStatus",
    "SigningProfile",
    "SigningStatus",
    "TimestampProvider",
    "aggregate_status",
    "bundle_trust_from_projection",
    "classify_bundle_trust",
    "read_timestamp_provider_from_ssm",
    "sign_artifact",
    "sign_off",
    "verify_artifact",
]
