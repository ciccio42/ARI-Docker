#!/bin/bash

# Build ROS1
cd /ros1_ws
source /opt/ros/noetic/setup.bash
catkin_make
source devel/setup.bash

# Run ROS1 in background
roslaunch ari_manager ari_manager.launch &

bash 
# Build e source ROS2
cd /ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --packages-select demo_launch
source install/setup.bash

# Run ROS2 in foreground
ros2 launch demo_launch run_bridges.launch.py


