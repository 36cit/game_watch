# SPDX-FileCopyrightText: 2026 Naoki Kidoguchi
# SPDX-License-Identifier: BSD-3-Clause
"""Tests for game_watch.frame_node.read_recent."""

from game_watch.frame_node import read_recent


def test_read_recent_window(tmp_path):
    """Only the last window values are returned."""
    log = tmp_path / 'f.log'
    log.write_text('10\n20\n30\n40\n')
    assert read_recent(str(log), 2) == [30.0, 40.0]


def test_read_recent_missing(tmp_path):
    """A missing file gives an empty list."""
    assert read_recent(str(tmp_path / 'none.log'), 10) == []
