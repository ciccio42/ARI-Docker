#!/usr/bin/env python3

import rospy
import actionlib
import threading
import json
import roslibpy
from play_motion_msgs.msg import PlayMotionAction, PlayMotionGoal
from std_msgs.msg import String


class AriMotionClient:
    def __init__(self, robot_ip: str, robot_port: int):
        self.client = actionlib.SimpleActionClient('/play_motion', PlayMotionAction)
        rospy.loginfo("Waiting for /play_motion action server...")
        self.client.wait_for_server()

        self._loop_active = False
        self._loop_thread = None
        self._loop_lock = threading.Lock()

        self.ros_client = roslibpy.Ros(host=robot_ip, port=robot_port)
        self.ros_client.run()
        rospy.loginfo(f"Connesso a rosbridge @ {robot_ip}:{robot_port}")

        # self.web_command_topic = roslibpy.Topic(
        #     self.ros_client,
        #     '/ari/display/web_command',
        #     'std_msgs/String'
        # )
        # self.web_command_topic.subscribe(self._web_command_callback)

        self.speaking_topic = roslibpy.Topic(
            self.ros_client,
            '/ari/is_speaking',
            'std_msgs/Bool'
        )
        self.speaking_topic.subscribe(self._speaking_callback)

        # Subscriber to do specifical motion during the execution
        self.sub = rospy.Subscriber("/ari_motion_request", String, self._motion_request_callback)

        self.execute_motion("alive_1")

        rospy.loginfo("Ari Motion Manager Node ready.")

    def _speaking_callback(self, message):
        if message['data']:
            self._start_arms_loop()
        else:
            self._stop_arms_loop()
            self.execute_motion("alive_1")

    # Callback for the stop/start demo msg

    # def _web_command_callback(self, message):
    #     try:
    #         payload = json.loads(message['data'])
    #         action = payload.get("action")

    #         if action == "activate_system":
    #             rospy.loginfo("activate_system received → start loop arms_motion")
    #             self._start_arms_loop()
    #         elif action == "deactivate_system" or action == "stop_game":
    #             rospy.loginfo("deactivate_system received → stop loop")
    #             self._stop_arms_loop()
    #             self.execute_motion("alive_1")

    #     except Exception as e:
    #         rospy.logerr(f"Error parsing web_command: {e}")

    # Loop arm motion

    def _start_arms_loop(self):
        with self._loop_lock:
            if self._loop_active:
                rospy.logwarn("Loop arms_motion already active.")
                return
            self._loop_active = True

        self._loop_thread = threading.Thread(target=self._arms_loop_worker, daemon=True)
        self._loop_thread.start()

    def _stop_arms_loop(self):
        with self._loop_lock:
            if not self._loop_active:
                return
            self._loop_active = False

        self.client.cancel_goal()

        if self._loop_thread is not None:
            self._loop_thread.join(timeout=5.0)
            self._loop_thread = None

        rospy.loginfo("Loop arms_motion stopped.")

    def _arms_loop_worker(self):
        while not rospy.is_shutdown():
            with self._loop_lock:
                if not self._loop_active:
                    break

            rospy.loginfo("Loop arms_motion")
            self.execute_motion("arms_motion")
            rospy.sleep(0.1)

        rospy.loginfo("Loop worker arms_motion finished.")

    # Single motion after stop demo

    def _motion_request_callback(self, msg):
        rospy.loginfo(f"Received motion request: {msg.data}")
        self.execute_motion(msg.data)

    def execute_motion(self, motion_name, skip_planning=True):
        goal = PlayMotionGoal()
        goal.motion_name = motion_name
        goal.skip_planning = skip_planning
        goal.priority = 0

        rospy.loginfo(f"Sending motion goal: {motion_name}")
        self.client.send_goal(goal)
        self.client.wait_for_result(rospy.Duration(20.0))

        result = self.client.get_state()
        if result == actionlib.GoalStatus.SUCCEEDED:
            rospy.loginfo(f"Motion '{motion_name}' completata.")
            return True
        else:
            rospy.logwarn(f"Motion '{motion_name}' terminata con stato: {result}")
            return False

    def shutdown(self):
        self._stop_arms_loop()
        self.web_command_topic.unsubscribe()
        self.ros_client.terminate()


if __name__ == "__main__":
    try:
        rospy.init_node('ari_motion_manager')
        node = AriMotionClient(robot_ip="10.68.0.1", robot_port=9090)  
        rospy.spin()
    except rospy.ROSInterruptException:
        rospy.loginfo("Shutting down motion manager node.")
    finally:
        node.shutdown()