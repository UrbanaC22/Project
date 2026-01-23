import os

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
from launch_ros.actions import Node


def generate_launch_description():
    custom_bot_share = FindPackageShare('custom_bot')

    nav_params_file = PathJoinSubstitution(
        [custom_bot_share, 'config', 'slam_nav_params.yaml']
    )
    rviz_config = PathJoinSubstitution(
        [custom_bot_share, 'urdf.rviz']
    )
    my_map = PathJoinSubstitution(
        [custom_bot_share, 'maps', 'map.yaml']
    )

    # Keep this commented block for when you want SLAM again
    '''
    slam_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('slam_toolbox'),
                'launch',
                'online_async_launch.py'
            ])
        ]),
        launch_arguments={
            'slam_params_file': nav_params_file,
            'use_sim_time': 'true',
        }.items()
    )
    '''

    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('nav2_bringup'),
                'launch',
                'bringup_launch.py'
            ])
        ]),
        launch_arguments={
            'map': my_map,
            'params_file': nav_params_file,
            'use_sim_time': 'true'
        }.items()
    )
    
    cmd_vel_relay = Node(
    package='custom_bot',
    executable='cmd_vel_relay.py',
    name='cmd_vel_relay',
    output='screen',
    parameters=[{'use_sim_time': True}]
    )


    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config],
        parameters=[{'use_sim_time': True}]
    )

    return LaunchDescription([
        # slam_launch,  
        nav2_launch,
        cmd_vel_relay,
        rviz,
    ])


'''
Node(
            package='topic_tools',
            executable='relay',
            arguments=['/odometry/filtered', '/odom'],
            output='screen',
            parameters=[{'use_sim_time': True}]
        ),'''
