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

"""OSCAL extraction adapter for the Cairn Provenance_System.

Implements the `oscal-interop` capability spec surfaces consumed by
the validate-bundle Lambda: OSCAL layer media-type classification
([OSCAL-002]), content-derived schema-version dispatch ([OSCAL-001]),
per-layer metadata extraction ([OSCAL-003]), OSCAL artifact
reference generation ([OSCAL-007.01]), and a single
permanent-failure exception type for routing to
`artifact.validation-failed` ([OSCAL-005]).

The package is a thin layer over `oscal_bindings` (the `oscal-bindings`
PyPI distribution). Schema parsing, model construction, and back-matter
element factories live upstream; this package owns the Cairn-specific
composition: how the parsed document drives version gating, what the
Metadata_Index expects, and how the artifact reference's rlinks are
shaped from ECR + S3 URIs.
"""

from cairn_oscal.dispatch import (
    DEFAULT_MAX_OSCAL_LAYER_BYTES,
    is_supported_version,
    oscal_layer_too_large_error,
    parse_oscal_layer,
)
from cairn_oscal.errors import OscalErrorKind, OscalExtractionError
from cairn_oscal.extraction import (
    OscalDocType,
    OscalLayerMetadata,
    extract_oscal_metadata,
)
from cairn_oscal.media_type import OSCAL_JSON_MEDIA_TYPE, is_oscal_layer
from cairn_oscal.reference import make_artifact_reference

__all__ = [
    "DEFAULT_MAX_OSCAL_LAYER_BYTES",
    "OSCAL_JSON_MEDIA_TYPE",
    "OscalDocType",
    "OscalErrorKind",
    "OscalExtractionError",
    "OscalLayerMetadata",
    "extract_oscal_metadata",
    "is_oscal_layer",
    "is_supported_version",
    "make_artifact_reference",
    "oscal_layer_too_large_error",
    "parse_oscal_layer",
]
