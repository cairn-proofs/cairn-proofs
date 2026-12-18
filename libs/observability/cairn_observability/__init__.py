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

"""Shared observability utilities for Cairn Provenance_System Lambdas.

Built directly on OpenTelemetry primitives (loaded by the ADOT Lambda
layer) and `aws_lambda_powertools.Metrics` for EMF-based CloudWatch
metric emission. This module is the project-side seam that satisfies
the `observability` capability spec — W3C trace context extraction with
span fallback, per-invocation scope via `observability_scope`, the
`StructuredJsonFormatter` JSON log output with `LoggingInstrumentor`-
driven trace correlation, `ObservabilityKeys` constants for the canonical
field-name vocabulary, and `Metrics` + `MetricUnit` re-exported from
Powertools for EMF emission.
"""

from cairn_observability.keys import ObservabilityKeys
from cairn_observability.log import StructuredJsonFormatter, configure_root_logger
from cairn_observability.metrics import (
    Metrics,
    MetricUnit,
    metric_namespace,
    set_stage_default_dimension,
)
from cairn_observability.scope import (
    TraceContext,
    extract_trace_context,
    inject_trace_context,
    observability_scope,
)
from cairn_observability.tracing import configure_tracing

__all__ = [
    "MetricUnit",
    "Metrics",
    "ObservabilityKeys",
    "StructuredJsonFormatter",
    "TraceContext",
    "configure_root_logger",
    "configure_tracing",
    "extract_trace_context",
    "inject_trace_context",
    "metric_namespace",
    "observability_scope",
    "set_stage_default_dimension",
]
