import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node


def generate_launch_description():
    # Start livox_ros_driver2 separately before this launch file. FAST-LIO expects
    # /livox/lidar and /livox/imu from the driver.
    fast_lio_path = get_package_share_directory('fast_lio')
    pgo_path = get_package_share_directory('aloam_velodyne')

    default_fast_lio_config_path = os.path.join(fast_lio_path, 'config')
    default_rviz_config_path = os.path.join(
        pgo_path, 'rviz_cfg', 'fastlio_mid360_slam.rviz')

    use_sim_time = LaunchConfiguration('use_sim_time')
    fast_lio_config_path = LaunchConfiguration('fast_lio_config_path')
    fast_lio_config_file = LaunchConfiguration('fast_lio_config_file')
    save_directory = LaunchConfiguration('save_directory')
    rviz_use = LaunchConfiguration('rviz')
    rviz_cfg = LaunchConfiguration('rviz_cfg')

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        DeclareLaunchArgument('fast_lio_config_path', default_value=default_fast_lio_config_path),
        DeclareLaunchArgument('fast_lio_config_file', default_value='mid360.yaml'),
        DeclareLaunchArgument('save_directory', default_value='/tmp/fast_lio_slam/'),
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('rviz_cfg', default_value=default_rviz_config_path),

        Node(
            package='fast_lio',
            executable='fastlio_mapping',
            name='laser_mapping',
            output='screen',
            parameters=[
                PathJoinSubstitution([fast_lio_config_path, fast_lio_config_file]),
                {'use_sim_time': use_sim_time},
            ],
        ),
        Node(
            package='aloam_velodyne',
            executable='alaserPGO',
            name='laser_pgo',
            output='screen',
            parameters=[{
                'use_sim_time': use_sim_time,
                'cloud_topic': '/cloud_registered_lidar',
                'odom_topic': '/Odometry',
                'gps_topic': '/gps/fix',
                'save_directory': save_directory,
                'keyframe_meter_gap': 1.0,
                'keyframe_deg_gap': 10.0,
                'sc_dist_thres': 0.2,
                'sc_max_radius': 80.0,
                'mapviz_filter_size': 0.1,
                'use_gps': False,
            }],
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', rviz_cfg],
            condition=IfCondition(rviz_use),
        ),
    ])
