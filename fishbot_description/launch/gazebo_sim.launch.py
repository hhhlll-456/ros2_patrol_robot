import os
import launch 
import launch_ros
from ament_index_python.packages import get_package_share_directory
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():  
    # 获取功能包 share 路径并安全拼接 URDF 文件路径
    robot_name_in_model = "fishbot"
    urdf_tutorial_path = get_package_share_directory('fishbot_description')
    
    # 使用 os.path.join 拼接路径更安全
    default_model_path = os.path.join(urdf_tutorial_path, 'urdf', 'fishbot', 'fishbot.urdf.xacro')
    default_world_path = os.path.join(urdf_tutorial_path, 'world', 'custom_room.sdf')

    # 声明 launch 参数
    action_declare_arg_mode_path = launch.actions.DeclareLaunchArgument(
        name='model',
        default_value=str(default_model_path),
        description='URDF的绝对路径'
    )

    # 解析 Xacro 生成 robot_description
    robot_description = launch_ros.parameter_descriptions.ParameterValue(
        launch.substitutions.Command(
            ['xacro ', launch.substitutions.LaunchConfiguration('model')]
        ),
        value_type=str
    )

    # 启动 robot_state_publisher 节点
    robot_state_publisher_node = launch_ros.actions.Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description}]
    )

    # 2. 适配 Gazebo Harmonic：使用 ros_gz_sim 替换 gazebo_ros
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    launch_gazebo = launch.actions.IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
        ),
        # gz_args 传入 -r 自动运行和 SDF 世界文件路径
        launch_arguments={'gz_args': f'-r {default_world_path}'}.items()
    )

    # 3. 适配 Gazebo Harmonic：使用 create 节点加载机器人模型（修复了 -entry -> -entity）
    spawn_entity_node = launch_ros.actions.Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-topic', 'robot_description',
            '-name', robot_name_in_model,
        ],
        output='screen'
    )

    # === 桥接节点：将 Gazebo 的话题转发给 ROS 2 ===
    # 注意：TF、odom、joint_states 已由 diff_drive_controller + robot_state_publisher
    # 通过 ros2_control 发布，不在桥接中重复，避免坐标系冲突
    start_gazebo_bridge_node = launch_ros.actions.Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            # 桥接时钟 (Gazebo -> ROS 2) — slam_toolbox 必须使用 sim time
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            # 桥接激光雷达数据 (Gazebo -> ROS 2) — SLAM 必需
            '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
            # 桥接 IMU 数据 (Gazebo -> ROS 2)
            '/imu@sensor_msgs/msg/Imu[gz.msgs.IMU',
            # 相机数据桥接
            '/camera/points@sensor_msgs/msg/PointCloud2[gz.msgs.PointCloudPacked',
            '/camera/image@sensor_msgs/msg/Image[gz.msgs.Image',
            '/camera/depth_image@sensor_msgs/msg/Image[gz.msgs.Image',
            '/camera/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo'
        ],
        output='screen'
    )


    load_joint_state_controller=launch.actions.ExecuteProcess(
        cmd=['ros2','control','load_controller','--set-state','active','fishbot_joint_state_broadcaster'],
        output='screen'
    )

    # Twist → TwistStamped 转换节点：teleop 发 Twist，控制器要 TwistStamped
    twist_to_stamped_node = launch_ros.actions.Node(
        package='fishbot_description',
        executable='twist_to_stamped.py',
        name='twist_to_stamped_converter',
        output='screen',
    )

    # load_fishbot_effort_controller=launch.actions.ExecuteProcess(
    #         cmd=['ros2','control','load_controller','--set-state','active','fishbot_effort_controller'],
    #         output='screen'
    #     )

    load_fishbot_diff_drive_controller=launch.actions.ExecuteProcess(
            cmd=['ros2','control','load_controller','--set-state','active','fishbot_diff_drive_controller'],
            output='screen'
        )


    return launch.LaunchDescription([
        action_declare_arg_mode_path,
        robot_state_publisher_node,
        launch_gazebo,
        spawn_entity_node,
        start_gazebo_bridge_node,

        launch.actions.RegisterEventHandler(
            event_handler=launch.event_handlers.OnProcessExit(
                target_action=spawn_entity_node,
                on_exit=[load_joint_state_controller],
            )
        ),

        launch.actions.RegisterEventHandler(
                    event_handler=launch.event_handlers.OnProcessExit(
                        target_action=load_joint_state_controller,
                        on_exit=[load_fishbot_diff_drive_controller],
                    )
                ),

        twist_to_stamped_node,
    ])