cmake_minimum_required(VERSION 3.0.2)
project(play_motion_msgs)

find_package(catkin REQUIRED COMPONENTS
  actionlib_msgs
  actionlib
  message_generation
)

add_action_files(
  FILES
  PlayMotion.action
)

generate_messages(
  DEPENDENCIES
  actionlib_msgs
)

catkin_package(
  CATKIN_DEPENDS actionlib_msgs actionlib message_runtime
)
