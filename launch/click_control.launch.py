import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, Shutdown
from launch.conditions import IfCondition
from launch.substitutions import EqualsSubstitution, LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    tb3_gazebo = get_package_share_directory('turtlebot3_gazebo')
    tb3_fake = get_package_share_directory('turtlebot3_fake_node')

    with open(os.path.join(tb3_gazebo, 'urdf', 'turtlebot3_burger.urdf')) as f:
        robot_description = f.read()

    camera = LaunchConfiguration('camera')

    return LaunchDescription([
        DeclareLaunchArgument('camera', default_value='sim', choices=['sim', 'real']),
        DeclareLaunchArgument('video_device', default_value='/dev/video0'),
        DeclareLaunchArgument('rviz', default_value='true'),

        Node(
            package='click_control',
            executable='camera_sim_node',
            condition=IfCondition(EqualsSubstitution(camera, 'sim')),
        ),
        Node(
            package='image_publisher',
            executable='image_publisher_node',
            name='camera',
            parameters=[{
                'filename': LaunchConfiguration('video_device'),
                'publish_rate': 15.0,
            }],
            remappings=[('image_raw', '/camera/image_raw')],
            condition=IfCondition(EqualsSubstitution(camera, 'real')),
        ),
        Node(
            package='turtlebot3_fake_node',
            executable='turtlebot3_fake_node',
            parameters=[os.path.join(tb3_fake, 'param', 'burger.yaml')],
        ),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_description}],
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', os.path.join(tb3_gazebo, 'rviz', 'tb3_gazebo.rviz')],
            condition=IfCondition(LaunchConfiguration('rviz')),
        ),
        Node(
            package='click_control',
            executable='click_control_node',
            output='screen',
            on_exit=Shutdown(),
        ),
    ])
