import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    TimerAction,
)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')
    slam_toolbox_dir = get_package_share_directory('slam_toolbox')
    simple_move_nav2_dir = get_package_share_directory('simple_move_nav2')

    navigation_launch = os.path.join(
        nav2_bringup_dir, 'launch', 'navigation_launch.py'
    )
    slam_launch = os.path.join(
        slam_toolbox_dir, 'launch', 'online_async_launch.py'
    )

    default_nav2_params = os.path.join(
        simple_move_nav2_dir, 'config', 'nav2_params.yaml'
    )
    default_slam_params = os.path.join(
        simple_move_nav2_dir, 'config', 'slam.yaml'
    )

    use_sim_time = LaunchConfiguration('use_sim_time')
    nav2_params_file = LaunchConfiguration('params_file')
    slam_params_file = LaunchConfiguration('slam_params_file')
    start_slam = LaunchConfiguration('start_slam')

    # Start SLAM exactly once as part of this launch. Do not start a second
    # slam_toolbox process in a separate terminal while this launch is active.
    slam = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(slam_launch),
        launch_arguments={
            'slam_params_file': slam_params_file,
            'use_sim_time': use_sim_time,
        }.items(),
        condition=IfCondition(start_slam),
    )

    navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(navigation_launch),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'params_file': nav2_params_file,
            'autostart': 'true',
            'use_composition': 'False',
        }.items(),
    )

    # Allow Gazebo, robot_state_publisher and EKF time to expose their TF tree
    # before SLAM subscribes to the first scans. Start Nav2 after SLAM.
    delayed_slam = TimerAction(period=3.0, actions=[slam])
    delayed_navigation = TimerAction(period=6.0, actions=[navigation])

    # Nav2 velocity output -> ros2_control Husky controller input.
    velocity_relay = Node(
        package='topic_tools',
        executable='relay',
        name='husky_velocity_relay',
        arguments=[
            '/cmd_vel',
            '/husky_velocity_controller/cmd_vel_unstamped',
        ],
        output='screen',
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time', default_value='true',
            description='Use the Gazebo simulation clock',
        ),
        DeclareLaunchArgument(
            'start_slam', default_value='true',
            description='Start one online SLAM Toolbox instance',
        ),
        DeclareLaunchArgument(
            'params_file', default_value=default_nav2_params,
            description='Nav2 parameter file',
        ),
        DeclareLaunchArgument(
            'slam_params_file', default_value=default_slam_params,
            description='SLAM Toolbox parameter file',
        ),
        delayed_slam,
        delayed_navigation,
        velocity_relay,
    ])
