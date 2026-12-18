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

"""OCI manifest types, Config_Blob schema, SHA-256 digest helpers, and
annotation/category constants for the Cairn Provenance_System.

Implements the `artifact-ingestion` capability spec surfaces consumed by
validate-bundle, archive-to-s3, and update-metadata Lambdas.
"""

from cairn_oci.annotations import (
    LAYER_REQUIRED_TITLE,
    MANIFEST_OPTIONAL,
    MANIFEST_REQUIRED,
    PINNED_CREATED,
    CairnAnnotations,
)
from cairn_oci.categories import (
    ALIAS_FORMS,
    ARTIFACT_KINDS,
    NAME_SLUG_MAX_LEN,
    TAG_FORM_ALS,
    TAG_FORM_CHN,
    TAG_FORM_REF,
    ArtifactLocation,
    ArtifactLocator,
    InvalidArtifactKindError,
    InvalidIdError,
    InvalidTagError,
    ParsedTag,
    ReservedForm,
    alias_tag_of,
    derive_slug,
    digest_prefix,
    is_alias_tag,
    normalize_artifact_kind,
)
from cairn_oci.config_blob import (
    CONFIG_BLOB_MEDIA_TYPE,
    NOTARY_SIGNATURE_ARTIFACT_TYPE,
    NOTARY_SIGNATURE_MEDIA_TYPE,
    OCI_EMPTY_MEDIA_TYPE,
    OCI_IMAGE_INDEX_MEDIA_TYPE,
    RESOURCE_ARTIFACT_TYPE,
    RESOURCE_MEDIA_TYPE,
    RETAIN_UNTIL_ANNOTATION,
    WORM_RECEIPT_ARTIFACT_TYPE,
    ConfigBlob,
    OscalReferences,
    SkipReason,
    classify_pipeline_internal,
)
from cairn_oci.digest import (
    DIGEST_ALGO,
    compute_sha256_digest,
    format_digest,
    parse_digest,
    verify_digest,
)
from cairn_oci.identity import (
    CAIRN_NAMESPACE,
    resource_uuid_for,
)
from cairn_oci.manifest import (
    MAX_ARTIFACT_SIZE_BYTES,
    MAX_CONTENT_LAYERS,
    Descriptor,
    OciManifest,
)
from cairn_oci.producer_attestation import (
    INTOTO_STATEMENT_MEDIA_TYPE,
    PRODUCER_ATTESTATION_ARTIFACT_TYPE,
    PRODUCER_PREDICATE_TYPE,
    InvalidStatementError,
    ProducerAttestationReferrer,
    build_producer_statement,
    identity_triple,
    read_claim_from_statement,
    subject_digest_matches,
)

__all__ = [
    "ALIAS_FORMS",
    "ARTIFACT_KINDS",
    "CAIRN_NAMESPACE",
    "CONFIG_BLOB_MEDIA_TYPE",
    "DIGEST_ALGO",
    "INTOTO_STATEMENT_MEDIA_TYPE",
    "LAYER_REQUIRED_TITLE",
    "MANIFEST_OPTIONAL",
    "MANIFEST_REQUIRED",
    "MAX_ARTIFACT_SIZE_BYTES",
    "MAX_CONTENT_LAYERS",
    "NAME_SLUG_MAX_LEN",
    "NOTARY_SIGNATURE_ARTIFACT_TYPE",
    "NOTARY_SIGNATURE_MEDIA_TYPE",
    "OCI_EMPTY_MEDIA_TYPE",
    "OCI_IMAGE_INDEX_MEDIA_TYPE",
    "PINNED_CREATED",
    "PRODUCER_ATTESTATION_ARTIFACT_TYPE",
    "PRODUCER_PREDICATE_TYPE",
    "RESOURCE_ARTIFACT_TYPE",
    "RESOURCE_MEDIA_TYPE",
    "RETAIN_UNTIL_ANNOTATION",
    "TAG_FORM_ALS",
    "TAG_FORM_CHN",
    "TAG_FORM_REF",
    "WORM_RECEIPT_ARTIFACT_TYPE",
    "ArtifactLocation",
    "ArtifactLocator",
    "CairnAnnotations",
    "ConfigBlob",
    "Descriptor",
    "InvalidArtifactKindError",
    "InvalidIdError",
    "InvalidStatementError",
    "InvalidTagError",
    "OciManifest",
    "OscalReferences",
    "ParsedTag",
    "ProducerAttestationReferrer",
    "ReservedForm",
    "SkipReason",
    "alias_tag_of",
    "build_producer_statement",
    "classify_pipeline_internal",
    "compute_sha256_digest",
    "derive_slug",
    "digest_prefix",
    "format_digest",
    "identity_triple",
    "is_alias_tag",
    "normalize_artifact_kind",
    "parse_digest",
    "read_claim_from_statement",
    "resource_uuid_for",
    "subject_digest_matches",
    "verify_digest",
]
