# SPDX-FileCopyrightText: 2026 Naoki Kidoguchi
# SPDX-License-Identifier: BSD-3-Clause
"""Tests for game_watch.lag."""

from game_watch.lag import diagnose, jitter, loss_rate, mean_rtt


def test_mean_rtt():
    """Lost samples are ignored in the mean."""
    assert mean_rtt([20.0, 30.0, None]) == 25.0


def test_mean_rtt_all_lost():
    """All samples lost gives 0.0."""
    assert mean_rtt([None, None]) == 0.0


def test_mean_rtt_empty():
    """An empty list gives 0.0."""
    assert mean_rtt([]) == 0.0


def test_jitter():
    """Jitter is the mean absolute difference of neighbors."""
    assert jitter([20.0, 22.0, 25.0]) == 2.5


def test_jitter_ignores_lost():
    """Lost samples are skipped before comparing neighbors."""
    assert jitter([20.0, None, 24.0]) == 4.0


def test_jitter_stable():
    """A constant RTT has no jitter."""
    assert jitter([10.0, 10.0, 10.0]) == 0.0


def test_jitter_too_few():
    """Fewer than two samples gives 0.0."""
    assert jitter([10.0]) == 0.0


def test_loss_rate():
    """One lost out of four is 25 percent."""
    assert loss_rate([20.0, None, 22.0, 25.0]) == 25.0


def test_loss_rate_none_lost():
    """No loss gives 0.0."""
    assert loss_rate([20.0, 22.0]) == 0.0


def test_loss_rate_empty():
    """An empty list gives 0.0."""
    assert loss_rate([]) == 0.0



def test_diagnose_good():
    """Values under every threshold give good."""
    assert diagnose(20.0, 2.0, 0.0, 100.0, 30.0, 5.0) == 'good'


def test_diagnose_problems():
    """Each exceeded threshold is reported."""
    result = diagnose(200.0, 50.0, 10.0, 100.0, 30.0, 5.0)
    assert result == 'high latency, high jitter, packet loss'


def test_diagnose_boundary():
    """A value equal to the threshold is not a problem."""
    assert diagnose(100.0, 30.0, 5.0, 100.0, 30.0, 5.0) == 'good'