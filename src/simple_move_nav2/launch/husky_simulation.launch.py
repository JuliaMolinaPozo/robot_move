import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    ExecuteProcess,
    RegisterEventHandler,
    TimerAction,
    SetEnvironmentVariable,
)
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.substitutions import (
    Command,
    FindExecutable,
    LaunchConfiguration,
    PathJoinSubstitution
)
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():

    # World
    world = LaunchConfiguration('world')

    world_path = os.path.expanduser(
        '~/robot_move/worlds/escenario_7x7.sdf'
    )

    # Husky controller configuration
    controller_config = PathJoinSubstitution([
        FindPackageShare('husky_control'),
        'config',
        'control.yaml'
    ])
    # EKF configuration
    ekf_config = PathJoinSubstitution([
        FindPackageShare('simple_move_nav2'),
        'config',
        'ekf.yaml'
    ])

    # Husky Xacro
    robot_description = Command([
        FindExecutable(name='xacro'),
        ' ',
        PathJoinSubstitution([
            FindPackageShare('husky_description'),
            'urdf',
            'husky.urdf.xacro'
        ]),
        ' ',
        'is_sim:=true',
        ' ',
        'gazebo_controllers:=',
        controller_config
    ])

    robot_description_param = {
        'robot_description': ParameterValue(
            robot_description,
            value_type=str
        )
    }

    # Gazebo model path
    husky_share = get_package_share_directory('husky_description')
    husky_parent = os.path.dirname(husky_share)

    gazebo_model_path = SetEnvironmentVariable(
        name='GAZEBO_MODEL_PATH',
        value=[
            os.environ.get('GAZEBO_MODEL_PATH', ''),
            ':',
            '/usr/share/gazebo-11/models:',
            husky_parent
        ]
    )

    # Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[
            robot_description_param,
            {'use_sim_time': True}
        ]
    )

    # Gazebo server
    gazebo_server = ExecuteProcess(
        cmd=[
            'gzserver',
            '--verbose',
            '-s', 'libgazebo_ros_init.so',
            '-s', 'libgazebo_ros_factory.so',
            world
        ],
        output='screen'
    )

    # Gazebo graphical interface
    gazebo_client = ExecuteProcess(
        cmd=['gzclient'],
        output='screen',
        condition=IfCondition(LaunchConfiguration('gui'))
    )

    # Spawn Husky
    spawn_husky = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        name='spawn_husky',
        arguments=[
            '-entity', 'husky',
            '-topic', 'robot_description',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.133'
        ],
        output='screen'
    )

    # Spawn joint state broadcaster
    spawn_joint_state = Node(
        package='controller_manager',
        executable='spawner',
        arguments=[
            'joint_state_broadcaster',
            '--controller-manager', '/controller_manager',
            '--controller-manager-timeout', '120'
        ],
        output='screen'
    )

    # Spawn differential drive controller
    spawn_velocity_controller = Node(
        package='controller_manager',
        executable='spawner',
        arguments=[
            'husky_velocity_controller',
            '--controller-manager', '/controller_manager',
            '--controller-manager-timeout', '120'
        ],
        output='screen'
    )
    # Extended Kalman Filter
    ekf_node = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_filter_node',
        output='screen',
        parameters=[ekf_config]
    )

    # Start joint state broadcaster after spawning the robot
    start_joint_state = RegisterEventHandler(
        OnProcessExit(
            target_action=spawn_husky,
            on_exit=[spawn_joint_state]
        )
    )

    # Start velocity controller after joint state broadcaster
    start_velocity_controller = RegisterEventHandler(
        OnProcessExit(
            target_action=spawn_joint_state,
            on_exit=[spawn_velocity_controller]
        )
    )
    # Start EKF after velocity controller
    start_ekf = RegisterEventHandler(
        OnProcessExit(
            target_action=spawn_velocity_controller,
            on_exit=[ekf_node]
        )
    )

    return LaunchDescription([

        DeclareLaunchArgument(
            'world',
            default_value=world_path,
            description='Gazebo world'
        ),

        DeclareLaunchArgument(
            'gui',
            default_value='false',
            description='Launch the Gazebo graphical client (disabled by default for performance)'
        ),

        gazebo_model_path,

        robot_state_publisher,

        gazebo_server,

        gazebo_client,

        TimerAction(
            period=5.0,
            actions=[spawn_husky]
        ),

        start_joint_state,

        start_velocity_controller,

        start_ekf
    ])
