#!/usr/bin/env python3
"""
Twist → TwistStamped 转换器
订阅 /cmd_vel (Twist)，发布 (TwistStamped) 到差速控制器的默认话题
"""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, TwistStamped


class TwistToStamped(Node):
    def __init__(self):
        super().__init__('twist_to_stamped_converter')

        self._pub = self.create_publisher(
            TwistStamped,
            '/fishbot_diff_drive_controller/cmd_vel',
            10
        )

        self._sub = self.create_subscription(
            Twist,
            '/cmd_vel',
            self._callback,
            10
        )

        self.get_logger().info('TwistStamped converter ready')

    def _callback(self, msg: Twist):
        out = TwistStamped()
        out.header.stamp = self.get_clock().now().to_msg()
        out.header.frame_id = 'base_footprint'
        out.twist = msg
        self._pub.publish(out)


def main():
    rclpy.init()
    node = TwistToStamped()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
