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

"""mint-tag Lambda package.

Entry point: ``cairn_lambda_mint_tag.handler.lambda_handler``.

The post-archive canonical-tag-minting stage. Triggered by
``artifact.archived``, it reads the validate-recorded ``artifactKind`` from the
durable Metadata_Index row (never re-deriving it from the event),
builds the single ``{artifact-kind}--_ref--{digest}`` tag through the grammar
authority (the ``digest`` segment being the Manifest_Digest prefix), and emits
an ECR ``PutImage``-with-tag on the already-stored manifest digest. The step is
idempotent / re-drivable on the digest.
"""

from cairn_lambda_mint_tag.handler import lambda_handler

__all__ = ["lambda_handler"]
