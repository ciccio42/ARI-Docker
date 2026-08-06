import numpy as np
import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32
from audio_common_msgs.msg import AudioData
from messages.msg import MetaMic, AudioStamped
from rcl_interfaces.srv import GetParameters, SetParameters
from rclpy.wait_for_message import wait_for_message
import message_filters as mf
from message_filters import ApproximateTimeSynchronizer, Subscriber
from utils.ros_utils import *
from pathlib import Path
from scipy.io.wavfile import write
import os
import uuid
import wave
import numpy as np
from datetime import datetime


def pcm2float(sig, dtype='float32'):
    """Convert PCM signal to floating point with a range from -1 to 1.
    Use dtype='float32' for single precision.
    Parameters
    ----------
    sig : array_like
        Input array, must have integral type.
    dtype : data type, optional
        Desired (floating point) data type.
    Returns
    -------
    numpy.ndarray
        Normalized floating point data.
    See Also
    --------
    float2pcm, dtype
    """
    sig = np.asarray(sig)
    if sig.dtype.kind not in 'iu':
        raise TypeError("'sig' must be an array of integers")
    dtype = np.dtype(dtype)
    if dtype.kind != 'f':
        raise TypeError("'dtype' must be a floating point type")

    i = np.iinfo(sig.dtype)
    abs_max = 2 ** (i.bits - 1)
    offset = i.min + abs_max
    return (sig.astype(dtype) - offset) / abs_max
    

class Handler(Node):
    
    rate: int
    chuncks_len: int
    slop: float
    
    PARAMETERS = [
        ROS2Param("slop", value=30, dest="slop"),
    ]

    NODE_NAME = "audio_conversion_node"

    def __init__(self):
        super().__init__(self.NODE_NAME)
        init_parameters(self, self.PARAMETERS)
        self.get_meta()
        self.vad_threshold: int = self.get_parameter(self.PARAMETERS[0].name).value #seconds
        self.sub_audio = mf.Subscriber(self, AudioData, "/speech_audio/respeaker")
        self.sub_doa = mf.Subscriber(self, Int32, "/sound_direction/respeaker")
        self._filter = ApproximateTimeSynchronizer([self.sub_audio, self.sub_doa], queue_size=10, slop=self.slop, allow_headerless=True)
        self._filter.registerCallback(self.audio_callback)
        # Subscription
        self._sub_audio_respeaker = self.create_subscription(
            AudioData,
            "/audio/respeaker",
            self.audio_callback_raw,
            10  # QoS depth
        )

        # Publishers
        self._pub_audio_raw = self.create_publisher(AudioStamped, "/audio/raw", 10)
        self.pub = self.create_publisher(AudioStamped, "/audio", 10)
        self.get_logger().info(f"{self.NODE_NAME} started")

        self.debug=False
    
    def node_loop(self):
        rclpy.spin(self)
    
    def audio_callback_raw(self, msg: AudioData):
        data = np.frombuffer(msg.data, dtype=np.int16)
        data_float32 = pcm2float(data)
        if isinstance(data_float32, np.ndarray):
            data_float32 = data_float32.tolist()
        out_msg = AudioStamped()
        out_msg.header.stamp = self.get_clock().now().to_msg()
        out_msg.audio.data = data_float32
        self._pub_audio_raw.publish(out_msg)
    
    def audio_callback(self, msg: AudioData, doa: Int32):
        doa = doa.data
        self.get_logger().info(f"Publishing audio with {doa}")
        data = np.frombuffer(msg.data, dtype=np.int16)
        data_float32 = pcm2float(data)
        if isinstance(data_float32, np.ndarray):
            #write("test.wav", self.rate, data_float32)
            data_float32 = data_float32.tolist()
        out_msg = AudioStamped()
        out_msg.header.stamp = self.get_clock().now().to_msg()
        out_msg.audio.data = data_float32
        out_msg.doa = int(doa)

        if self.debug:
            # -----------------------
            # Save WAV file
            # -----------------------
            # Convert raw buffer to int16 numpy array
            data_int16 = np.frombuffer(msg.data, dtype=np.int16)
            tmp_dir = "/ros2_ws/src/tmp/ros_audio"
            os.makedirs(tmp_dir, exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"audio_{timestamp}_{uuid.uuid4().hex[:8]}.wav"
            filepath = os.path.join(tmp_dir, filename)

            sample_rate = self.rate  # Make sure this is defined (e.g., 16000)

            with wave.open(filepath, "wb") as wf:
                wf.setnchannels(1)          # Change if stereo
                wf.setsampwidth(2)          # 16-bit = 2 bytes
                wf.setframerate(sample_rate)
                wf.writeframes(data_int16.tobytes())

            self.get_logger().info(f"Saved WAV file to {filepath}")


        self.pub.publish(out_msg)
    
    def get_meta(self):

        def set_meta_mic(msg: MetaMic):
            self.rate = msg.sample_rate
            self.chuncks_len = msg.chunks_len
        
        status, msg_mic = wait_for_message(MetaMic, self, "/meta/mic", time_to_wait=25, qos_profile=LATCH_PROFILE)
        if not status:
            raise Exception("Meta Mic Microphone not received")
        set_meta_mic(msg_mic)

def main():
    if not rclpy.ok():
        rclpy.init()
    node = Handler()
    node.node_loop()

if __name__ == "__main__":
    main()