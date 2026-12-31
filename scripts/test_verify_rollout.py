from itertools import chain, cycle, repeat

from scripts.verify_rollout import wait_for_rollout


def check(answers, **options):
    source = iter(answers)
    return wait_for_rollout(
        lambda: next(source), "new", matches=5, interval=0, **options
    )


def test_finished_rollout_passes_after_the_old_version_stops():
    assert check(chain(["old", "new", "error: 502"], repeat("new")), timeout=5)


def test_paused_rollout_with_both_versions_fails():
    assert not check(cycle(["new", "new", "old"]), timeout=0.05)


def test_unreachable_site_fails():
    assert not check(repeat("error: timed out"), timeout=0.05)
