#!/usr/bin/env python

import rospy
from std_msgs.msg import String
from hri_msgs.msg import Expression

class AriExpressionBridge(object):
    def __init__(self):

        self.pub = rospy.Publisher("/robot_face/expression", 
                                   Expression, 
                                   queue_size=10)
        
        self.sub = rospy.Subscriber("/ari/expression", 
                                    String, 
                                    self.expression_callback)
        
        rospy.loginfo("AriExpressionBridge node started. Listening on /ari/expression...")

    def expression_callback(self, msg):

        received_expr = msg.data
        rospy.logdebug("Received expression command: %s", received_expr)
        
        out_msg = Expression()
        out_msg.expression = received_expr
        
        self.pub.publish(out_msg)

if __name__ == "__main__":
    try:
        rospy.init_node("ari_expression_bridge_node")
        
        node = AriExpressionBridge()
        
        rospy.spin()
        
    except rospy.ROSInterruptException:
        rospy.loginfo("Shutting down AriExpressionBridge node.")