# SPDX-FileCopyrightText: 2026 Naoki Kidoguchi
# SPDX-License-Identifier: BSD-3-Clause
"""Read a frame time log and publish FPS statistics."""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, Float32, Int32

from game_watch.frametime import (
    average_fps, count_spikes, fps_low1, parse_frametimes)


def read_recent(path, window):
    """Return the last window frame times of the log, or [] if unreadable."""
    try:
        with open(path) as f:
            text = f.read()
    except OSError:
        return []
    return parse_frametimes(text)[-window:]


class FrameNode(Node):
    """Publish FPS, 1% low and spike count from a frame time log."""

    def __init__(self):
        """Declare parameters, create publishers and a timer."""
        super().__init__('frame_node')
        self.declare_parameter('path', 'frametimes.log')
        self.declare_parameter('period', 1.0)
        self.declare_parameter('window', 600)
        self.declare_parameter('min_fps', 30.0)
        self.pub_fps = self.create_publisher(Float32, 'frame/fps', 10)
        self.pub_low1 = self.create_publisher(Float32, 'frame/fps_low1', 10)
        self.pub_spikes = self.create_publisher(Int32, 'frame/spikes', 10)
        self.pub_alert = self.create_publisher(Bool, 'frame/alert', 10)
        period = self.get_parameter('period').value
        self.timer = self.create_timer(period, self.on_timer)

    def on_timer(self):
        """Read the log and publish the statistics."""
        path = self.get_parameter('path').value
        window = self.get_parameter('window').value
        min_fps = self.get_parameter('min_fps').value
        times = read_recent(path, window)

        fps = Float32()
        fps.data = float(average_fps(times))
        low1 = Float32()
        low1.data = float(fps_low1(times))
        spikes = Int32()
        spikes.data = count_spikes(times)
        alert = Bool()
        alert.data = bool(times) and fps.data < min_fps

        self.pub_fps.publish(fps)
        self.pub_low1.publish(low1)
        self.pub_spikes.publish(spikes)
        self.pub_alert.publish(alert)


def main():
    """Run the node."""
    rclpy.init()
    rclpy.spin(FrameNode())