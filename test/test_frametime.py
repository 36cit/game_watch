# SPDX-FileCopyrightText: 2026 Naoki Kidoguchi
# SPDX-License-Identifier: BSD-3-Clause
"""Tests for game_watch.frametime."""

from game_watch.frametime import (
    average_fps, count_spikes, fps_low1, parse_frametimes)


def test_parse_skips_invalid():
    """Blank, text and non-positive lines are ignored."""
    assert parse_frametimes('10\n\nabc\n-5\n0\n20\n') == [10.0, 20.0]


def test_average_fps():
    """Four frames of 10 ms are 100 FPS."""
    assert average_fps([10.0] * 4) == 100.0


def test_average_fps_empty():
    """No frames gives 0.0."""
    assert average_fps([]) == 0.0


def test_fps_low1():
    """With 100 frames, the 1% low is the slowest single frame."""
    times = [10.0] * 99 + [50.0]
    assert fps_low1(times) == 20.0


def test_fps_low1_empty():
    """No frames gives 0.0."""
    assert fps_low1([]) == 0.0


def test_count_spikes():
    """Frames over twice the median are spikes."""
    assert count_spikes([10.0, 10.0, 10.0, 30.0]) == 1


def test_count_spikes_none():
    """A steady stream has no spikes."""
    assert count_spikes([10.0] * 5) == 0


def test_count_spikes_empty():
    """No frames gives 0."""
    assert count_spikes([]) == 0
