#!/bin/bash
set -e

# ── Source ROS2 foxy ───────────────────────────────────────
source /opt/ros/foxy/setup.bash

# ── Source ROS1 Noetic ───────────────────────────────────────
source /opt/ros/noetic/setup.bash



echo "========================================="
echo " ROS1/ROS2 Bridge Container"
echo "========================================="
echo "  ROS_MASTER_URI : $ROS_MASTER_URI"
echo "  ROS_HOSTNAME   : $ROS_HOSTNAME"
echo "  ROS_DOMAIN_ID  : $ROS_DOMAIN_ID"
echo "  RMW_IMPL       : $RMW_IMPLEMENTATION"
echo "========================================="

# ── Wait for roscore on the host ─────────────────────────────
# Since roscore runs on the same machine (host network), we just
# wait until the ROS master is reachable before starting the bridge.

#echo "Waiting for roscore at $ROS_MASTER_URI ..."
#until rostopic list > /dev/null 2>&1; do
#  echo "  roscore not ready yet, retrying in 2s..."
#  sleep 2
#done
#echo "roscore is up — starting bridge."

# ── Launch bridge ─────────────────────────────────────────────
# The CMD from the Dockerfile (or docker-compose command:) is passed as args here.
# Examples:
#   dynamic_bridge --bridge-all-topics
#   parameter_bridge /my_topic@std_msgs/msg/String[std_msgs/String

exec ros2 run ros1_bridge "$@"