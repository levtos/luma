from pathlib import Path

import pytest
from kaleido_sdk import Manifest

ROOT = Path(__file__).parents[1]


@pytest.fixture(scope="session")
def manifest() -> Manifest:
    return Manifest.model_validate_json((ROOT / "manifest.json").read_bytes())
