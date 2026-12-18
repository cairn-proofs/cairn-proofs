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

"""Signing_Profile reference ([SIGN-001], [SIGN-003])."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

# Logical Signing_Profile labels (genus = artifact; the signer of a sign-off is
# the Attesting Reviewer, NOT a read-only auditor — see the audit-lexicon
# scope-down decision). These are internal discriminator labels used to
# distinguish the two profile kinds; the deployed AWS Signer physical names
# (``{appName}_artifact_{pipeline_signing,reviewer_signoff}_{qualifier}``) are
# bound at the ARN level via SSM, not by string-matching these constants.
PIPELINE_PROFILE_NAME: Final[str] = "artifact-pipeline-signing"
REVIEWER_PROFILE_NAME: Final[str] = "artifact-reviewer-signoff"


@dataclass(frozen=True)
class SigningProfile:
    """An AWS Signer Signing_Profile reference (name + ARN + signing platform)."""

    name: str
    arn: str
    platform_id: str = "Notation-OCI-SHA384-ECDSA"

    @classmethod
    def pipeline(cls, arn: str) -> SigningProfile:
        return cls(name=PIPELINE_PROFILE_NAME, arn=arn)

    @classmethod
    def reviewer(cls, arn: str) -> SigningProfile:
        return cls(name=REVIEWER_PROFILE_NAME, arn=arn)
