# SPDX-FileCopyrightText: 2026 Naoki Kidoguchi
# SPDX-License-Identifier: BSD-3-Clause
"""Compute frame rate statistics from frame times in milliseconds."""


def parse_frametimes(text):
    """Return frame times (ms) from text, one value per line."""
    times = []
    for line in text.splitlines():
        try:
            value = float(line)
        except ValueError:
            continue
        if value > 0:
            times.append(value)
    return times


def average_fps(times):
    """Return the average FPS over the frame times."""
    if not times:
        return 0.0
    return 1000.0 * len(times) / sum(times)


def fps_low1(times):
    """Return the FPS of the slowest 1 percent of frames (1% low)."""
    if not times:
        return 0.0
    worst = sorted(times, reverse=True)
    count = max(1, len(worst) // 100)
    return 1000.0 * count / sum(worst[:count])


def count_spikes(times, factor=2.0):
    """Return how many frames took more than factor times the median."""
    if not times:
        return 0
    median = sorted(times)[len(times) // 2]
    return sum(1 for t in times if t > median * factor)
