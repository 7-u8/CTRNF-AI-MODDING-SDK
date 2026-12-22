"""Without Skin Maker the tests that need it are skipped instead of failing."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ctrsdk import config  # noqa: E402

if not config.skinmaker_path(config.load()):
    config.use_skinmaker = lambda *a: pytest.skip('needs CTR NF Skin Maker', allow_module_level=True)
