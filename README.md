# FAST_LIO_SLAM ROS2 Humble

This branch migrates `FAST_LIO_SLAM` to a ROS2 Humble colcon workspace for a
Livox MID360 data flow:

```text
livox_ros_driver2 MID360 -> fast_lio -> alaserPGO
```

The ROS1/catkin layout is not supported on this branch. The preserved ROS1
source files are kept only as legacy references where they are not part of the
current acceptance path.

## Workspace Layout

```text
FAST_LIO_SLAM/
  src/
    FAST-LIO/     # ROS2 fast_lio package, LiDAR-inertial odometry
    SC-PGO/       # ROS2 aloam_velodyne package, Scan Context PGO node
```

ROS2 package names:

- `fast_lio`
- `aloam_velodyne`

## Dependencies

Use the ROS2 Humble Docker/container environment for this repository.

Required runtime/build dependencies:

- ROS2 Humble desktop/base packages
- `colcon`
- `livox_ros_driver2`
- `pcl_ros`, `pcl_conversions`
- Eigen3, PCL, OpenCV
- GTSAM development package

On Ubuntu 22.04/Humble the non-Livox dependencies are typically installed with:

```bash
sudo apt update
sudo apt install \
  python3-colcon-common-extensions \
  ros-humble-pcl-ros \
  ros-humble-pcl-conversions \
  libeigen3-dev \
  libpcl-dev \
  libopencv-dev \
  libgtsam-dev
```

`livox_ros_driver2` must be available in the same ROS2 environment, either
installed or built in the same/underlay workspace and sourced before running.
The default MID360 input topics are:

- LiDAR: `/livox/lidar`
- IMU: `/livox/imu`

## Build

From the repository root inside the ROS2 Humble container:

```bash
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
```

Build outputs are ignored by git:

- `build/`
- `install/`
- `log/`

## Run

Start `livox_ros_driver2` separately so it publishes MID360 `CustomMsg` and IMU
topics, then start the SLAM pipeline.

Full MID360 SLAM pipeline:

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch aloam_velodyne mid360_slam.launch.py
```

FAST-LIO only:

```bash
ros2 launch fast_lio mapping.launch.py config_file:=mid360.yaml
```

PGO only, when FAST-LIO is already running:

```bash
ros2 launch aloam_velodyne fastlio_mid360_pgo.launch.py
```

Disable RViz2 when running headless:

```bash
ros2 launch aloam_velodyne mid360_slam.launch.py rviz:=false
```

## Main Topics

FAST-LIO subscribes:

- `/livox/lidar` (`livox_ros_driver2/msg/CustomMsg`)
- `/livox/imu` (`sensor_msgs/msg/Imu`)

FAST-LIO publishes:

- `/Odometry`
- `/path`
- `/cloud_registered`
- `/cloud_registered_body`
- `/cloud_registered_lidar`
- `/Laser_map`

`alaserPGO` subscribes by default:

- `/cloud_registered_lidar`
- `/Odometry`
- `/gps/fix` only when GPS is enabled

`alaserPGO` publishes:

- `/aft_pgo_odom`
- `/aft_pgo_path`
- `/aft_pgo_map`
- `/loop_scan_local`
- `/loop_submap_local`

Main frames:

- `camera_init`
- `body`
- `aft_pgo`

## MID360 Configuration

The default configuration is `src/FAST-LIO/config/mid360.yaml`.

Important defaults:

- `common.lid_topic: /livox/lidar`
- `common.imu_topic: /livox/imu`
- `preprocess.lidar_type: 1`
- `preprocess.scan_line: 4`
- `publish.scan_bodyframe_pub_en: true`
- `pcd_save.pcd_save_en: true`

Check and calibrate the extrinsic parameters before field use:

- `mapping.extrinsic_T`
- `mapping.extrinsic_R`
- `mapping.extrinsic_est_en`

## Data And Map Saving

FAST-LIO provides a `map_save` service and can save PCD files when
`pcd_save.pcd_save_en` is enabled. PGO writes keyframe scans and trajectory text
files under `save_directory`, which defaults to:

```text
/tmp/fast_lio_slam/
```

Override it from launch when needed:

```bash
ros2 launch aloam_velodyne mid360_slam.launch.py save_directory:=/tmp/my_slam_run/
```

## Verification

Useful checks after building:

```bash
ros2 interface show livox_ros_driver2/msg/CustomMsg
ros2 launch fast_lio mapping.launch.py config_file:=mid360.yaml rviz:=false
ros2 launch aloam_velodyne fastlio_mid360_pgo.launch.py rviz:=false
```

With live MID360 data or a rosbag2 replay, confirm these topics publish:

```bash
ros2 topic hz /Odometry
ros2 topic hz /cloud_registered_lidar
ros2 topic hz /aft_pgo_odom
ros2 topic hz /aft_pgo_path
ros2 topic hz /aft_pgo_map
```

Use RViz2 with `mid360_slam.launch.py` to inspect FAST-LIO map/path, PGO
map/path, and TF.

## Migration Notes

- Build system migrated from `catkin` to `ament_cmake`.
- ROS APIs migrated from `roscpp`, `tf`, and ROS1 launch files to `rclcpp`,
  `tf2_ros`, and Python ROS2 launch files.
- FAST-LIO uses `livox_ros_driver2::msg::CustomMsg` for Livox MID360 input.
- SC-PGO currently builds the PGO integration node `alaserPGO`; A-LOAM
  odometry/mapping helper nodes remain as legacy source and are not installed as
  part of this ROS2 Humble acceptance path.
