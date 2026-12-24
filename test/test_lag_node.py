# SPDX-FileCopyrightText: 2026 Naoki Kidoguchi
# SPDX-License-Identifier: BSD-3-Clause
"""Tests for game_watch.lag_node.measure_rtt."""

import socket

from game_watch.lag_node import measure_rtt


def test_measure_rtt_success():
    """A listening local server gives a small positive RTT."""
    server = socket.socket()
    server.bind(('127.0.0.1', 0))
    server.listen()
    port = server.getsockname()[1]
    try:
        rtt = measure_rtt('127.0.0.1', port, timeout=1.0)
    finally:
        server.close()
    assert rtt is not None
    assert 0.0 <= rtt < 1000.0


def test_measure_rtt_refused():
    """A closed port gives None (counted as loss)."""
    server = socket.socket()
    server.bind(('127.0.0.1', 0))
    port = server.getsockname()[1]
    server.close()
    assert measure_rtt('127.0.0.1', port, timeout=1.0) is None


def test_measure_rtt_bad_host():
    """An unresolvable host gives None."""
    assert measure_rtt('invalid.invalid', 80, timeout=1.0) is None
