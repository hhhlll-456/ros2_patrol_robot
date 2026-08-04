import os
import launch
import launch_ros
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    urdf_tutorial_path = get_package_share_directory('fishbot_description')
    default_rviz_config_path = os.path.join(urdf_tutorial_path, 'config', 'rviz', 'display_model.rviz')

    rviz_node = launch_ros.actions.Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', default_rviz_config_path]
    )

    return launch.LaunchDescription([
        rviz_node
    ])
