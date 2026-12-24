
# SPDX-FileCopyrightText: 2026 Naoki Kidoguchi
# SPDX-License-Identifier: BSD-3-Clause
"""Test ROS 2 topic and service communication."""

import time

from game_watch.frame_node import FrameNode
from game_watch.lag_node import LagNode
import rclpy
from std_msgs.msg import Float32
from std_srvs.srv import Trigger


def test_frame_communication(tmp_path):
    """Check that the frame node publishes FPS."""
    path = tmp_path / 'frametimes.log'
    path.write_text('20\n20\n20\n')

    rclpy.init()
    node = FrameNode()
    observer = rclpy.create_node('frame_test')
    received = []

    node.set_parameters([
        rclpy.parameter.Parameter('path', value=str(path))
    ])

    subscription = observer.create_subscription(
        Float32, 'frame/fps',
        lambda msg: received.append(msg.data), 10)

    try:
        deadline = time.monotonic() + 10.0
        while not received and time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.1)
            rclpy.spin_once(observer, timeout_sec=0.1)

        assert received
        assert abs(received[-1] - 50.0) < 0.01
    finally:
        observer.destroy_subscription(subscription)
        observer.destroy_node()
        node.destroy_node()
        rclpy.shutdown()


def test_lag_communication(monkeypatch):
    """Check that the lag node publishes RTT and answers a service."""
    monkeypatch.setattr(
        'game_watch.lag_node.measure_rtt',
        lambda host, port, timeout: 20.0)

    rclpy.init()
    node = LagNode()
    observer = rclpy.create_node('lag_test')
    received = []

    subscription = observer.create_subscription(
        Float32, 'lag/rtt',
        lambda msg: received.append(msg.data), 10)
    client = observer.create_client(Trigger, 'lag/diagnose')

    try:
        deadline = time.monotonic() + 10.0
        while not received and time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.1)
            rclpy.spin_once(observer, timeout_sec=0.1)

        assert received
        assert abs(received[-1] - 20.0) < 0.01
        assert client.wait_for_service(timeout_sec=5.0)

        future = client.call_async(Trigger.Request())
        deadline = time.monotonic() + 10.0

        while not future.done() and time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.1)
            rclpy.spin_once(observer, timeout_sec=0.1)

        assert future.done()
        assert future.result().success
        assert future.result().message == 'good'
    finally:
        observer.destroy_subscription(subscription)
        observer.destroy_node()
        node.destroy_node()
        rclpy.shutdown()
