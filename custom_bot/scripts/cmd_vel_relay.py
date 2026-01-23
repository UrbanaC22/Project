#!/usr/bin/env python3
"""
cmd_vel_relay.py
Relay node that converts Twist messages to TwistStamped messages

Subscription: /cmd_vel (geometry_msgs/msg/Twist)
Publication: /diff_drive_controller/cmd_vel (geometry_msgs/msg/TwistStamped)
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, TwistStamped

class CmdVelRelay(Node):
    def __init__(self):
        super().__init__('cmd_vel_relay')
        
        # Subscribe to /cmd_vel (Twist)
        self.subscription = self.create_subscription(
            Twist,
            '/cmd_vel',
            self.cmd_vel_callback,
            10
        )
        
        # Publish to /diff_drive_controller/cmd_vel (TwistStamped)
        self.publisher = self.create_publisher(
            TwistStamped,
            '/diff_drive_controller/cmd_vel',
            10
        )
        
        self.get_logger().info('Velocity relay node started')

    def cmd_vel_callback(self, msg: Twist):
        # Create TwistStamped message
        stamped_msg = TwistStamped()
        
        # Add timestamp and frame_id
        stamped_msg.header.stamp = self.get_clock().now().to_msg()
        stamped_msg.header.frame_id = 'base_link'
        
        # Copy twist data
        stamped_msg.twist = msg
        
        # Publish
        self.publisher.publish(stamped_msg)

def main(args=None):
    rclpy.init(args=args)
    node = CmdVelRelay()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
