import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    package_share = get_package_share_directory('simple_move_nav2')
    simulation_launch = os.path.join(
        package_share, 'launch', 'husky_simulation.launch.py'
    )
    navigation_launch = os.path.join(
        package_share, 'launch', 'navigation.launch.py'
    )

    world = LaunchConfiguration('world')
    gui = LaunchConfiguration('gui')
    use_sim_time = LaunchConfiguration('use_sim_time')

    simulation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(simulation_launch),
        launch_arguments={
            'world': world,
            'gui': gui,
        }.items(),
    )

    navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(navigation_launch),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'start_slam': 'true',
        }.items(),
    )

    # The simulation launch spawns Husky and then starts ros2_control + EKF.
    # Wait for those components before launching SLAM and Nav2.
    delayed_navigation = TimerAction(period=12.0, actions=[navigation])

    return LaunchDescription([
        DeclareLaunchArgument(
            'world',
            default_value=os.path.expanduser(
                '~/robot_move/worlds/escenario_7x7.sdf'
            ),
            description='Gazebo world file',
        ),
        DeclareLaunchArgument(
            'gui',
            default_value='false',
            description='Start gzclient (disabled by default for performance)',
        ),
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use the Gazebo simulation clock',
        ),
        simulation,
        delayed_navigation,
    ])
