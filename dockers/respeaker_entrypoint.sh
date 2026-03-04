#!/bin/bash

cd /ros2_ws/
export ROS_DOMAIN_ID=0
export ROS_LOCALHOST_ONLY=0
source /opt/ros/humble/setup.bash
source install/setup.bash 
colcon build 

bash