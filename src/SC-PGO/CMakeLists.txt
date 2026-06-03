cmake_minimum_required(VERSION 3.8)
project(aloam_velodyne)

if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_CXX_FLAGS_RELEASE "-O3 -Wall -g")

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(nav_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(std_msgs REQUIRED)
find_package(tf2 REQUIRED)
find_package(tf2_ros REQUIRED)
find_package(pcl_conversions REQUIRED)

find_package(Eigen3 REQUIRED)
find_package(PCL REQUIRED)
find_package(OpenCV REQUIRED)
find_package(OpenMP REQUIRED)
find_package(GTSAM QUIET CONFIG)
if(NOT GTSAM_FOUND)
  find_package(gtsam QUIET CONFIG)
endif()
if(NOT GTSAM_FOUND AND NOT gtsam_FOUND)
  message(FATAL_ERROR
    "GTSAM was not found. alaserPGO requires the GTSAM development package. "
    "Install it first, for example: apt update && apt install libgtsam-dev, "
    "or set GTSAM_DIR/gtsam_DIR to the directory containing GTSAMConfig.cmake.")
endif()

if(TARGET GTSAM::gtsam)
  set(GTSAM_TARGET GTSAM::gtsam)
elseif(TARGET gtsam)
  set(GTSAM_TARGET gtsam)
else()
  set(GTSAM_TARGET gtsam)
endif()

set(dependencies
  rclcpp
  geometry_msgs
  nav_msgs
  sensor_msgs
  std_msgs
  tf2
  tf2_ros
  pcl_conversions
)

include_directories(
  include
  ${PCL_INCLUDE_DIRS}
  ${OpenCV_INCLUDE_DIRS}
  ${GTSAM_INCLUDE_DIR}
)

add_executable(alaserPGO
  src/laserPosegraphOptimization.cpp
  include/scancontext/Scancontext.cpp
)

target_compile_options(alaserPGO PRIVATE ${OpenMP_CXX_FLAGS})
target_link_libraries(alaserPGO
  ${PCL_LIBRARIES}
  ${OpenCV_LIBS}
  ${OpenMP_CXX_FLAGS}
  ${GTSAM_TARGET}
  Eigen3::Eigen
)
ament_target_dependencies(alaserPGO ${dependencies})

install(TARGETS alaserPGO
  DESTINATION lib/${PROJECT_NAME}
)

install(DIRECTORY launch/
  DESTINATION share/${PROJECT_NAME}/launch
  FILES_MATCHING PATTERN "*.launch.py"
)

install(DIRECTORY rviz_cfg/
  DESTINATION share/${PROJECT_NAME}/rviz_cfg
  FILES_MATCHING PATTERN "fastlio_mid360_slam.rviz"
)

install(DIRECTORY include/
  DESTINATION include
)

ament_package()
