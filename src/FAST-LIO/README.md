# FAST-LIO ROS2 Humble Package

This package is the ROS2 Humble `fast_lio` front-end used by the repository
root MID360 SLAM pipeline. It keeps the FAST-LIO/IKFoM/ikd-Tree algorithmic
core and migrates the ROS integration to ROS2.

## Current Target

- ROS2 distribution: Humble
- LiDAR target: Livox MID360
- Driver message: `livox_ros_driver2/msg/CustomMsg`
- Default config: `config/mid360.yaml`
- Node executable: `fastlio_mapping`

## Build

Build from the repository root:

```bash
source /opt/ros/humble/setup.bash
colcon build --symlink-install --packages-select fast_lio
source install/setup.bash
```

`livox_ros_driver2` must be available in the environment before building or
running this package.

## Run

```bash
ros2 launch fast_lio mapping.launch.py config_file:=mid360.yaml
```

Headless:

```bash
ros2 launch fast_lio mapping.launch.py config_file:=mid360.yaml rviz:=false
```

The launch file starts only FAST-LIO. Start `livox_ros_driver2` separately so
the MID360 topics are available.

## MID360 Topics

Subscribed:

- `/livox/lidar` (`livox_ros_driver2/msg/CustomMsg`)
- `/livox/imu` (`sensor_msgs/msg/Imu`)

Published:

- `/Odometry`
- `/path`
- `/cloud_registered`
- `/cloud_registered_body`
- `/cloud_registered_lidar`
- `/cloud_effected`
- `/Laser_map`

TF:

- parent frame: `camera_init`
- child frame: `body`

## Configuration

Edit `config/mid360.yaml` for hardware-specific settings.

Important defaults:

```yaml
common:
  lid_topic: /livox/lidar
  imu_topic: /livox/imu
  time_sync_en: false

preprocess:
  lidar_type: 1
  scan_line: 4
  timestamp_unit: 3

publish:
  scan_bodyframe_pub_en: true

pcd_save:
  pcd_save_en: true
```

Before field use, verify the LiDAR-to-IMU extrinsic values:

- `mapping.extrinsic_T`
- `mapping.extrinsic_R`
- `mapping.extrinsic_est_en`

## Map Saving

When `pcd_save.pcd_save_en` is true, the node accumulates scans for PCD output.
The node also exposes:

```bash
ros2 service call /map_save std_srvs/srv/Trigger {}
```

Large bags or long live runs can consume significant memory when
`pcd_save.interval` is `-1`.

## ROS2 Migration Notes

- `catkin` was replaced by `ament_cmake`.
- `roscpp` publishers/subscribers were migrated to `rclcpp`.
- ROS1 `tf` was replaced by `tf2_ros::TransformBroadcaster`.
- Livox input now uses `livox_ros_driver2::msg::CustomMsg`.
- ROS2 parameters are loaded from YAML using the `/**/ros__parameters` layout.
