from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python import get_package_share_directory
import os

def generate_launch_description():
    
    launch_directory = get_package_share_directory("demo_launch")
    params_yaml = os.path.join(launch_directory, "configs", "robot_params.yaml")
    action_servers_pkg = "action_servers"
    services_pkg = "services"
    
    return LaunchDescription([
        Node(
            package=action_servers_pkg,
            executable="tts",
            name="text_to_speech_server",
            parameters=[params_yaml]
        ),
        Node(
            package=action_servers_pkg,
            executable="rasa",
            name="rasa_server",
            parameters=[params_yaml]

        ),
        Node(
            package=action_servers_pkg,
            executable="stt",
            name="stt_server",
            parameters=[params_yaml]

        ),
        Node(
            package=action_servers_pkg,
            executable="face_following",
            name="face_following_server",
            parameters=[params_yaml]
        ),
        Node(
            package=services_pkg,
            executable="eyes_mng",
            name="eyes_server",
            parameters=[params_yaml]
        ),
        Node(
            package=action_servers_pkg,
            executable="webview",
            name="webview_server",
            parameters=[params_yaml]
        ),
        Node(
            package=action_servers_pkg,
            executable="animation",
            name="animation_server",
            parameters=[params_yaml]
        ),
        Node(
            package=services_pkg,
            executable="audio_player",
            name="audio_player_server",
            parameters=[params_yaml]
        ),
        Node(
            package=services_pkg,
            executable="pepper_sensors",
            name="pepper_sensors_server",
            parameters=[params_yaml]
        ),
        Node(
            package=services_pkg,
            executable="pepper_init_server",
            name="pepper_init_server",
            parameters=[params_yaml]
        ),
    ])