# SPDX-FileCopyrightText: 2026 Naoki Kidoguchi
# SPDX-License-Identifier: BSD-3-Clause
"""Compute latency statistics from round-trip time samples."""


def mean_rtt(samples):
    """Return the mean RTT in ms, ignoring lost samples (None)."""
    ok = [s for s in samples if s is not None]
    if not ok:
        return 0.0
    return sum(ok) / len(ok)


def jitter(samples):
    """Return the mean absolute difference of consecutive RTTs in ms."""
    ok = [s for s in samples if s is not None]
    if len(ok) < 2:
        return 0.0
    diffs = [abs(b - a) for a, b in zip(ok, ok[1:])]
    return sum(diffs) / len(diffs)


def loss_rate(samples):
    """Return the ratio of lost samples in percent."""
    if not samples:
        return 0.0
    lost = sum(1 for s in samples if s is None)
    return lost * 100.0 / len(samples)



def diagnose(rtt, jit, loss, max_rtt, max_jitter, max_loss):
    """Return a short status string for the given statistics."""
    problems = []
    if rtt > max_rtt:
        problems.append('high latency')
    if jit > max_jitter:
        problems.append('high jitter')
    if loss > max_loss:
        problems.append('packet loss')
    if not problems:
        return 'good'
    return ', '.join(problems)