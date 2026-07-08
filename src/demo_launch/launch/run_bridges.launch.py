from launch import LaunchDescription
from launch.actions import TimerAction, OpaqueFunction, LogInfo, ExecuteProcess
import subprocess
import os


def topic_exists(topic_name: str) -> bool:
    result = subprocess.run(
        ['ros2', 'topic', 'list'],
        capture_output=True, text=True
    )
    return topic_name in result.stdout.splitlines()


def try_launch_head_node(context, *args, **kwargs):
    # topic_exists('/head_controller/command') and 
    # topic_exists('/robot_face/expression')
    if topic_exists('/head_controller/command') and topic_exists('/ari/expression')  and topic_exists('/ari/publish_page') and topic_exists('/ari/is_speaking'): # and topic_exists('/ari_motion_request'):
        return [
            ExecuteProcess(
                cmd=[
                    '/opt/ros/foxy/lib/ros1_bridge/parameter_bridge',
                    'head_topics',
                    '__name:=ros1_bridge_head'
                ],
                env=clean_env(),
                output='screen'
            ),
        ]
    else:
        # Retry after 2 seconds
        return [
            TimerAction(
                period=2.0,
                actions=[OpaqueFunction(function=try_launch_head_node)]
            )
        ]
    
def clean_env():
    """Return environment without ROS_ARGS to prevent --ros-args injection."""
    env = os.environ.copy()
    env.pop('ROS_ARGS', None)
    return env

def generate_launch_description():
    return LaunchDescription([
        ExecuteProcess(
            cmd=[
                '/opt/ros/foxy/lib/ros1_bridge/parameter_bridge',
                'camera_topics',
                '__name:=ros1_bridge_cameras'
            ],
            env=clean_env(),
            output='screen'
        ),

        # ExecuteProcess(
        #     cmd=[
        #         '/opt/ros/foxy/lib/ros1_bridge/parameter_bridge',
        #         'head_topics',
        #         '__name:=ros1_bridge_head'
        #     ],
        #     env=clean_env(),
        #     output='screen'
        # ),

        # Poll every 2 seconds until /head_controller/command appears
        TimerAction(
             period=2.0,
            actions=[OpaqueFunction(function=try_launch_head_node)]
        ),
    ])