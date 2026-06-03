# SC-PGO ROS2 Humble Package

This package provides the ROS2 Humble `aloam_velodyne` package used for
Scan Context loop detection and GTSAM pose graph optimization behind FAST-LIO.

The current ROS2 acceptance path builds and runs only:

```text
alaserPGO
```

The original A-LOAM helper nodes (`scanRegistration`, `laserOdometry`,
`laserMapping`, `kittiHelper`) remain in the source tree as ROS1 legacy
references and are not built or installed by this ROS2 package.

## Build

From the repository root:

```bash
source /opt/ros/humble/setup.bash
colcon build --symlink-install --packages-select aloam_velodyne
source install/setup.bash
```

Required non-ROS dependencies include PCL, OpenCV, Eigen3, and GTSAM. On Ubuntu
22.04:

```bash
sudo apt install libpcl-dev libopencv-dev libeigen3-dev libgtsam-dev
```

## Run With FAST-LIO

Start FAST-LIO separately, then run PGO:

```bash
ros2 launch aloam_velodyne fastlio_mid360_pgo.launch.py
```

Or start FAST-LIO and PGO together:

```bash
ros2 launch aloam_velodyne mid360_slam.launch.py
```

Both launch files support `rviz:=false` for headless use.

## Default Interfaces

Subscribed:

- `/cloud_registered_lidar`
- `/Odometry`
- `/gps/fix` only when `use_gps` is true

Published:

- `/aft_pgo_odom`
- `/aft_pgo_path`
- `/aft_pgo_map`
- `/loop_scan_local`
- `/loop_submap_local`

TF:

- parent frame: `camera_init`
- child frame: `aft_pgo`

## Launch Parameters

Common launch parameters:

- `cloud_topic`, default `/cloud_registered_lidar`
- `odom_topic`, default `/Odometry`
- `gps_topic`, default `/gps/fix`
- `save_directory`, default `/tmp/fast_lio_slam/`
- `rviz`, default `true`
- `use_sim_time`, default `false`

`mid360_slam.launch.py` also accepts:

- `fast_lio_config_path`
- `fast_lio_config_file`, default `mid360.yaml`

## Saved Data

The node creates `save_directory` and writes:

- `optimized_poses.txt`
- `odom_poses.txt`
- `times.txt`
- `Scans/*.pcd`

Use an absolute path with a trailing slash or let the node normalize the path:

```bash
ros2 launch aloam_velodyne fastlio_mid360_pgo.launch.py \
  save_directory:=/tmp/fast_lio_slam_run/
```

## ROS2 Migration Notes

- Build system migrated to `ament_cmake`.
- `alaserPGO` migrated from ROS1 node APIs to `rclcpp`.
- TF publishing uses `tf2_ros::TransformBroadcaster`.
- FAST-LIO integration defaults were changed from ROS1 remaps to ROS2 launch
  parameters: `/cloud_registered_lidar` and `/Odometry`.
- `ceres/ceres.h` is no longer required by the built PGO node.
