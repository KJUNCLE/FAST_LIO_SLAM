import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    package_path = get_package_share_directory('aloam_velodyne')
    default_rviz_config_path = os.path.join(
        package_path, 'rviz_cfg', 'fastlio_mid360_slam.rviz')

    use_sim_time = LaunchConfiguration('use_sim_time')
    cloud_topic = LaunchConfiguration('cloud_topic')
    odom_topic = LaunchConfiguration('odom_topic')
    gps_topic = LaunchConfiguration('gps_topic')
    save_directory = LaunchConfiguration('save_directory')
    rviz_use = LaunchConfiguration('rviz')
    rviz_cfg = LaunchConfiguration('rviz_cfg')

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        DeclareLaunchArgument('cloud_topic', default_value='/cloud_registered_lidar'),
        DeclareLaunchArgument('odom_topic', default_value='/Odometry'),
        DeclareLaunchArgument('gps_topic', default_value='/gps/fix'),
        DeclareLaunchArgument('save_directory', default_value='/tmp/fast_lio_slam/'),
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('rviz_cfg', default_value=default_rviz_config_path),

        Node(
            package='aloam_velodyne',
            executable='alaserPGO',
            name='laser_pgo',
            output='screen',
            parameters=[{
                'use_sim_time': use_sim_time,
                'cloud_topic': cloud_topic,
                'odom_topic': odom_topic,
                'gps_topic': gps_topic,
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
