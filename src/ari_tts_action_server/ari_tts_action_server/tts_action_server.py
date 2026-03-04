import os
os.environ['PULSE_SERVER'] = 'unix:/run/user/1000/pulse/native'

import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.executors import MultiThreadedExecutor
from rclpy.callback_groups import ReentrantCallbackGroup

import pyttsx3
from gtts import gTTS
import pygame
import threading

from ari_tts_msg.action import Speak

class TTSActionServer(Node):

    def __init__(self):
        super().__init__('tts_action_server')

        self.declare_parameter('volume', 0.1)
        self._volume = self.get_parameter('volume').value
        
        self._lock = threading.Lock()
        self._cancelled = threading.Event()
        self._action_server = ActionServer(
            self,
            Speak,
            'AriTTSSpeak',
            execute_callback=self._execute_callback,
            goal_callback=self._goal_callback,
            cancel_callback=self._cancel_callback,
            callback_group=ReentrantCallbackGroup()
        )

        self.get_logger().info('TTS Action Server ready')

    def speak(self, text, lang='it'):
        """Synthesize and play speech. Returns True if completed, False if cancelled."""
        tmp_path = f"/tmp/tts_{threading.get_ident()}.mp3"
        self._cancelled.clear()

        try:
            self.get_logger().info(f'Generating TTS audio: "{text}" (lang={lang})')
            tts = gTTS(text=text, lang=lang)
            tts.save(tmp_path)
            self.get_logger().info(f'Audio saved to {tmp_path}')

            if not pygame.mixer.get_init():
                pygame.mixer.init()
                self.get_logger().info('pygame mixer initialised')

            pygame.mixer.music.load(tmp_path)
            pygame.mixer.music.set_volume(self._volume)
            pygame.mixer.music.play()
            self.get_logger().info('Playback started')

            clock = pygame.time.Clock()
            while pygame.mixer.music.get_busy():
                if self._cancelled.is_set():
                    pygame.mixer.music.stop()
                    self.get_logger().info('Playback interrupted by cancel')
                    return False
                clock.tick(10)

            self.get_logger().info('Playback finished successfully')
            return True

        finally:
            try:
                pygame.mixer.music.stop()
                pygame.mixer.quit()
            except Exception:
                pass
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
                self.get_logger().info(f'Temp file removed: {tmp_path}')

    def _goal_callback(self, goal_request):
        text_preview = goal_request.text[:50] + '...' if len(goal_request.text) > 50 else goal_request.text
        self.get_logger().info(f'Goal received: "{text_preview}" [lang={goal_request.language}]')
        return GoalResponse.ACCEPT

    def _cancel_callback(self, goal_handle):
        self.get_logger().info('Cancel requested — stopping playback')
        self._cancelled.set()
        try:
            pygame.mixer.music.stop()
        except Exception as e:
            self.get_logger().warn(f'Could not stop mixer on cancel: {e}')
        return CancelResponse.ACCEPT

    def _execute_callback(self, goal_handle):
        result = Speak.Result()
        msg = goal_handle.request.text
        lang = goal_handle.request.language or 'it'

        if not msg or not msg.strip():
            self.get_logger().warn('Goal received with empty text — aborting')
            goal_handle.abort()
            result.success = False
            result.message = 'Empty text'
            return result

        self.get_logger().info(f'Executing TTS: "{msg}" [lang={lang}]')

        with self._lock:
            try:
                completed = self.speak(msg, lang)

                if not completed or self._cancelled.is_set():
                    self.get_logger().info(f'TTS cancelled: "{msg}"')
                    goal_handle.canceled()
                    result.success = False
                    result.message = 'Cancelled'
                    return result

                self.get_logger().info(f'TTS succeeded: "{msg}"')
                goal_handle.succeed()
                result.success = True
                result.message = 'Speech completed successfully'

            except Exception as e:
                self.get_logger().error(f'TTS failed: {e}', throttle_duration_sec=1.0)
                goal_handle.abort()
                result.success = False
                result.message = str(e)

        return result


def main(args=None):
    rclpy.init(args=args)
    node = TTSActionServer()
    executor = MultiThreadedExecutor()
    executor.add_node(node)
    try:
        executor.spin()
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()