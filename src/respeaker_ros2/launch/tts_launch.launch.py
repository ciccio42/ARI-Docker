import os
from pathlib import Path
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.parameter_descriptions import ParameterFile
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    launch_directory = get_package_share_directory("demo_launch")
    params_yaml = os.path.join(launch_directory, "configs", "data_nodes_params.yaml")
    assert Path(params_yaml).exists(), f"{Path(params_yaml)} DOES NOT EXIST"
    
    volume_arg = DeclareLaunchArgument(
        'volume',
        default_value='0.2',
        description='TTS playback volume (0.0-1.0)'
    )

    return  LaunchDescription([
        volume_arg,

        #Mapping
            Node(
                package= "respeaker_ros2", 
                executable='audio_conversion_node',
                name='audio_conversion_node',
                parameters=[params_yaml], 
                output='screen',
            ),

        #Respeaker
        Node(
            package='respeaker_ros2',
            executable='respeaker_node',
            name='respeaker_node',
            output='screen',
            parameters=[params_yaml],
            remappings=[
                ('/audio', '/audio/respeaker'),
                ('/speech_audio', '/speech_audio/respeaker'),
                ('/sound_direction', '/sound_direction/respeaker'),
            ],
            respawn=True,
            respawn_delay=2.0
        ),

        #TTS Server
        Node(
            package='ari_tts_action_server',
            executable='tts_action_server',
            name='ari_tts_action_server',
            output='screen',
            parameters=[params_yaml, {'volume': LaunchConfiguration('volume')}],
        )
    ])