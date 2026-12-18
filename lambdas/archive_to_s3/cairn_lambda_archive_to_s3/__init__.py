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

"""archive-to-s3 Lambda package.

Entry point: ``cairn_lambda_archive_to_s3.handler.lambda_handler``.

Archives signed Artifact_Bundles to S3,
generates a WORM_Receipt, attaches it as an OCI Referrer. WORM_Enabled
is read from the ``WORM_ENABLED`` env var (default false).
"""

from cairn_lambda_archive_to_s3.handler import lambda_handler

__all__ = ["lambda_handler"]
