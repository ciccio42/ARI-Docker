#!/usr/bin/env python

import rospy
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

HEAD_JOINT_NAMES = ["head_1_joint", "head_2_joint"]  # yaw, pitch 

def reset_head():
    rospy.init_node('ari_head_reset_node', anonymous=True)

    publisher = rospy.Publisher(
        "/head_controller/command",
        JointTrajectory,
        queue_size=10
    )
    
    rate = rospy.Rate(10)
    while publisher.get_num_connections() == 0 and not rospy.is_shutdown():
        rospy.loginfo("Waiting for /head_controller/command subscriber...")
        rate.sleep()

    traj_msg = JointTrajectory()
    traj_msg.header.stamp = rospy.Time.now()
    traj_msg.joint_names = HEAD_JOINT_NAMES

    point = JointTrajectoryPoint()
    point.positions = [0.0, 0.0]       # yaw=0, pitch=0
    point.time_from_start = rospy.Duration(2.0)

    traj_msg.points.append(point)

    publisher.publish(traj_msg)
    rospy.loginfo("Head reset command sent → [yaw=0.0, pitch=0.0]")

    rospy.sleep(0.5)

if __name__ == '__main__':
    try:
        reset_head()
    except rospy.ROSInterruptException:
        rospy.loginfo("Shutting down ARI Head Reset node.")