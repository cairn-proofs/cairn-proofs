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

"""update-metadata Lambda package.

Entry point: ``cairn_lambda_update_metadata.handler.lambda_handler``.

Applies conditional DynamoDB writes for every ``evidence.*`` event on the
pipeline bus.
"""

from cairn_lambda_update_metadata.handler import lambda_handler

__all__ = ["lambda_handler"]
