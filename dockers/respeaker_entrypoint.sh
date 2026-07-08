#!/bin/bash

cd /ros2_ws/
# export ROS_DOMAIN_ID=0
# export ROS_LOCALHOST_ONLY=0
source /opt/ros/humble/setup.bash
# colcon build 
source install/setup.bash
ros2 launch respeaker_ros2 tts_launch.launch.py 
