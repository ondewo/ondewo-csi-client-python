# Copyright 2021-2026 ONDEWO GmbH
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
"""The declared ranges of the three sibling clients admit their whole major and stop before the next one.

The generated conversation_pb2.py uses five messages of ondewo-nlu-api, ondewo-s2t-api and ondewo-t2s-api by name,
and every release of their current majors has all five, so a sibling minor needs no release of this repository.
ondewo-csi, ondewo-sip and ondewo-vtsi resolve the sibling clients through these ranges, so a cap below the newest
minor makes all three unresolvable. A sibling MAJOR still has to force a decision here.
"""

import tomllib
from pathlib import Path
from typing import List

import pytest
from packaging.requirements import Requirement

REPO_ROOT: Path = Path(__file__).resolve().parents[2]


def _requirement(name: str) -> Requirement:
    """
    Read the one requirement of ``[project.dependencies]`` with the given name.

    Args:
        name (str):
            The distribution name, e.g. ``ondewo-nlu-client``.

    Returns:
        Requirement:
            The parsed requirement.
    """
    dependencies: List[str] = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"][
        "dependencies"
    ]
    requirements: List[Requirement] = [Requirement(line) for line in dependencies if Requirement(line).name == name]
    assert len(requirements) == 1, f"expected one {name} requirement, found {requirements}"
    return requirements[0]


@pytest.mark.parametrize(
    ("name", "version"),
    [
        ("ondewo-nlu-client", "7.4.0"),
        ("ondewo-nlu-client", "7.8.0"),
        ("ondewo-nlu-client", "7.99.0"),
        ("ondewo-s2t-client", "7.6.0"),
        ("ondewo-s2t-client", "7.8.0"),
        ("ondewo-s2t-client", "7.99.0"),
        ("ondewo-t2s-client", "6.7.0"),
        ("ondewo-t2s-client", "6.8.0"),
        ("ondewo-t2s-client", "6.99.0"),
    ],
)
def test_the_range_admits(name: str, version: str) -> None:
    """From its floor on, every minor of the sibling's current major serves the generated code."""
    assert _requirement(name).specifier.contains(version)


@pytest.mark.parametrize(
    ("name", "version"),
    [
        ("ondewo-nlu-client", "7.3.9"),
        ("ondewo-nlu-client", "8.0.0"),
        ("ondewo-s2t-client", "7.5.9"),
        ("ondewo-s2t-client", "8.0.0"),
        ("ondewo-t2s-client", "6.6.9"),
        ("ondewo-t2s-client", "7.0.0"),
    ],
)
def test_the_range_refuses(name: str, version: str) -> None:
    """Below the floor, and from the next major on, the range refuses."""
    assert not _requirement(name).specifier.contains(version)
