import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from overbuild.search.cache import clear_cache


@pytest.fixture(autouse=True)
def clean_cache() -> None:
    clear_cache()
