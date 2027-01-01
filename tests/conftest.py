"""Without the character engine (ctrchar) the tests that need it are skipped instead of failing."""
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ctrsdk import config  # noqa: E402

config.real_engine = config.engine

if not config.engine_path():
    config.engine = lambda *a: pytest.skip('needs the character engine (ctrchar)', allow_module_level=True)


# CTR_REQUIRE_GAME=1: a test that would be skipped fails instead, so that a run with the game cannot pass by skipping.
# The two tests that need developer data (files made from things this repository does not hold) say so and stay skips.
def _no_skip(report):
    if os.environ.get('CTR_REQUIRE_GAME') == '1' and report.skipped and not hasattr(report, 'wasxfail') and 'developer data' not in str(report.longrepr):
        report.outcome, report.longrepr = 'failed', 'CTR_REQUIRE_GAME=1 and skipped: %s' % (report.longrepr,)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    _no_skip(outcome.get_result())


@pytest.hookimpl(hookwrapper=True)
def pytest_make_collect_report(collector):
    outcome = yield
    _no_skip(outcome.get_result())
