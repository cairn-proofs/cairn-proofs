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

"""sign-bundle Lambda package.

Entry point: ``cairn_lambda_sign_bundle.handler.lambda_handler``.

Signs validated bundles via Notation + AWS Signer using the
artifact-pipeline-signing profile.
"""

from cairn_lambda_sign_bundle.handler import lambda_handler

__all__ = ["lambda_handler"]
