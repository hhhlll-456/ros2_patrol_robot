from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator
import rclpy


def main():
    rclpy.init()
    navigator = BasicNavigator() #节点类
    initial_pose = PoseStamped() #消息接口类
    initial_pose.header.frame_id = 'map'
    initial_pose.header.stamp = navigator.get_clock().now().to_msg()
    initial_pose.pose.position.x = 0.0
    initial_pose.pose.position.y = 0.0
    initial_pose.pose.orientation.w = 1.0
    navigator.setInitialPose(initial_pose) #发布消息
    navigator.waitUntilNav2Active()  # 等待导航变为可用状态
    rclpy.spin(navigator)
    rclpy.shutdown()