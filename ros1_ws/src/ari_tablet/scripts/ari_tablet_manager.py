#!/usr/bin/env python

import rospy
from pal_web_msgs.msg import WebGoTo
from std_msgs.msg import String

class AriTabletController:
    def __init__(self):
        rospy.init_node('ari_tablet_reset_node', anonymous=True)
        
        self.web_publisher = rospy.Publisher(
            "/web/go_to", 
            WebGoTo, 
            queue_size=10
        )
        
        self.reset_sub = rospy.Subscriber(
            "/ari/publish_page", 
            String, 
            self.reset_callback
        )

        rate = rospy.Rate(10)
        while self.web_publisher.get_num_connections() == 0 and not rospy.is_shutdown():
            rospy.loginfo("Waiting for subscriber on /web/go_to...")
            rate.sleep()

        msg = String(data="social")
        self.publish_web_page(msg.data)
        
        rospy.loginfo("ARI Tablet Controller node started. Waiting for commands on 'ari/publish_page'...")

    def publish_web_page(self, web_name):
        msg = WebGoTo()
        msg.type = WebGoTo.TOUCH_PAGE
        msg.value = web_name
        self.web_publisher.publish(msg)
        rospy.loginfo("Command sent to tablet: loading page '{}'".format(web_name))

    def reset_callback(self, msg):
        rospy.loginfo("Received command to publish page: '{}'".format(msg.data))
        self.publish_web_page(msg.data)

if __name__ == '__main__':
    try:
        node = AriTabletController()
        rospy.spin()
    except rospy.ROSInterruptException:
        rospy.loginfo("Shutting down ARI Tablet Controller node.")