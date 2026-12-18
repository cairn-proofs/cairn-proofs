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

"""Tiny shared helper for one-shot ``print error + return exit code`` flows.

The four subcommand handlers exit non-zero in ~20 different places with the
same shape: ``print(f"error: ...", file=sys.stderr); return N``. ``fail``
collapses each occurrence to a single ``return fail(...)`` call so the
exit-code/message pair stays adjacent and the handlers read top-to-bottom.

Multi-line bodies are supported via the ``hint`` parameter (printed on a
following line, no ``error:`` prefix) so callers like ``push.py``'s
immutable-tag hint stay verbatim.
"""

from __future__ import annotations

import sys


def fail(message: str, *, exit_code: int, hint: str | None = None) -> int:
    print(f"error: {message}", file=sys.stderr)
    if hint is not None:
        print(hint, file=sys.stderr)
    return exit_code
