import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.substitutions import PathJoinSubstitution
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_share = get_package_share_directory('custom_bot')
    install_share = os.path.dirname(pkg_share)
    
    gz_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=os.pathsep.join([os.environ.get('GZ_SIM_RESOURCE_PATH', ''), install_share])
    )
    
    urdf_file_path = os.path.join(pkg_share, 'urdf', 'custom_bot.urdf')
    my_world=os.path.join(pkg_share, 'world', 'depot.sdf')

    with open(urdf_file_path, 'r') as f:
        robot_description_content = f.read()
    robot_description = {'robot_description': robot_description_content}
    
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[robot_description, {'use_sim_time': True}]
    )
    
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([FindPackageShare('ros_gz_sim'), 'launch', 'gz_sim.launch.py'])
        ]),
        launch_arguments={'gz_args': f'-r {my_world}'}.items() #f string format very important (cuz of -r)
    )
    
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-topic', 'robot_description', '-name', 'custom_bot', '-allow_renaming', 'true'],
        output='screen'
    )
    
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
            '/camera/image@sensor_msgs/msg/Image[gz.msgs.Image',
            '/camera/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo',
            '/imu@sensor_msgs/msg/Imu[gz.msgs.IMU',
        ],
        output='screen',
        parameters=[{'use_sim_time': True}]
    )
    
    joint_state_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster'],
        output='screen',
        parameters=[{'use_sim_time': True}]
    )
    
    diff_drive_spawner = Node( 
        package='controller_manager',
        executable='spawner', 
        arguments=['diff_drive_controller'],
        output='screen',
        parameters=[{'use_sim_time': True}]
    )

    robot_localization_node = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_filter_node',
        output='screen',
        parameters=[os.path.join(pkg_share, 'config/ekf.yaml'), {'use_sim_time': True}]
    )
    
    '''
    teleop= Node(
        package='teleop_twist_keyboard',
        executable='teleop_twist_keyboard',
        name='teleop_twist_keyboard',
        output='screen',
        parameters=[{'use_sim_time': True}],  
        remappings=[('/cmd_vel', '/diff_drive_controller/cmd_vel')]
    )
    '''


    return LaunchDescription([
        gz_resource_path,
        robot_state_publisher_node,
        gazebo, 
        bridge,
        TimerAction(period=2.0, actions=[spawn_entity]),
        TimerAction(period=4.0, actions=[joint_state_spawner]),
        TimerAction(period=5.0, actions=[diff_drive_spawner]),
        TimerAction(period=6.0, actions=[robot_localization_node]),
        
    ])
