# SPDX-FileCopyrightText: 2026 Naoki Kidoguchi
# SPDX-License-Identifier: BSD-3-Clause
"""Measure TCP connect time to a host and publish RTT statistics."""

import socket
import time

from game_watch.lag import diagnose, jitter, loss_rate, mean_rtt
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, Float32
from std_srvs.srv import Trigger


def measure_rtt(host, port, timeout):
    """Return the TCP connect time in ms, or None on failure."""
    start = time.monotonic()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            pass
    except OSError:
        return None
    return (time.monotonic() - start) * 1000.0


class LagNode(Node):
    """Publish RTT, jitter and loss rate of a TCP endpoint."""

    def __init__(self):
        """Declare parameters, create publishers, service and timer."""
        super().__init__('lag_node')
        self.declare_parameter('host', 'example.com')
        self.declare_parameter('port', 80)
        self.declare_parameter('period', 1.0)
        self.declare_parameter('window', 20)
        self.declare_parameter('max_rtt', 100.0)
        self.declare_parameter('max_jitter', 30.0)
        self.declare_parameter('max_loss', 5.0)
        self.samples = []
        self.pub_rtt = self.create_publisher(Float32, 'lag/rtt', 10)
        self.pub_jitter = self.create_publisher(Float32, 'lag/jitter', 10)
        self.pub_loss = self.create_publisher(Float32, 'lag/loss', 10)
        self.pub_alert = self.create_publisher(Bool, 'lag/alert', 10)
        self.srv = self.create_service(
            Trigger, 'lag/diagnose', self.on_diagnose)
        period = self.get_parameter('period').value
        self.timer = self.create_timer(period, self.on_timer)

    def status(self):
        """Return the diagnosis string for the current samples."""
        get = self.get_parameter
        return diagnose(
            mean_rtt(self.samples), jitter(self.samples),
            loss_rate(self.samples),
            get('max_rtt').value, get('max_jitter').value,
            get('max_loss').value)

    def on_diagnose(self, request, response):
        """Answer the diagnose service with the current status."""
        response.success = self.status() == 'good'
        response.message = self.status()
        return response

    def on_timer(self):
        """Measure once and publish the statistics of the window."""
        host = self.get_parameter('host').value
        port = self.get_parameter('port').value
        period = self.get_parameter('period').value
        window = self.get_parameter('window').value

        self.samples.append(measure_rtt(host, port, timeout=period))
        self.samples = self.samples[-window:]

        for pub, value in (
                (self.pub_rtt, mean_rtt(self.samples)),
                (self.pub_jitter, jitter(self.samples)),
                (self.pub_loss, loss_rate(self.samples))):
            msg = Float32()
            msg.data = float(value)
            pub.publish(msg)

        alert = Bool()
        alert.data = self.status() != 'good'
        self.pub_alert.publish(alert)


def main():
    """Run the node."""
    rclpy.init()
    rclpy.spin(LagNode())
