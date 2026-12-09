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
import time
import wave
from piper import PiperVoice
from std_msgs.msg import String, Bool
from ari_tts_msg.action import Speak
from rcl_interfaces.msg import SetParametersResult


#TODO: Parametrize model path
# class TTSActionServer(Node):

#     def __init__(self):
#         super().__init__('tts_action_server')

#         self.declare_parameter('volume', 0.1)
#         self._volume = self.get_parameter('volume').value
        
#         self._lock = threading.Lock()
#         self._cancelled = threading.Event()

#         try:
#             pygame.mixer.init()
#             self.get_logger().info('Pygame mixer initialized.')
#         except Exception as e:
#             self.get_logger().error(f'Failed to initialize mixer: {e}')

#         self.model_path = "/ros2_ws/src/ari_tts_action_server/models/it_IT-paola-medium.onnx"
                
#         self._action_server = ActionServer(
#             self,
#             Speak,
#             'AriTTSSpeak',
#             execute_callback=self._execute_callback,
#             goal_callback=self._goal_callback,
#             cancel_callback=self._cancel_callback,
#             callback_group=ReentrantCallbackGroup()
#         )

#         self.get_logger().info('TTS Action Server ready')

#     def speak(self, text, lang='it'):
#         """Synthesize and play speech. Returns True if completed, False if cancelled."""
#         tmp_path = f"/ros2_ws/src/tmp/tts_audio_file.wav"
#         self._cancelled.clear()

#         piper_cmd = ["piper", "--model", self.model_path, "--output_file", tmp_path]

#         try:
#             self.get_logger().info(f'Generating TTS audio: "{text}" (lang={lang})')
            
#             process = subprocess.run(
#                 piper_cmd,
#                 input=text.encode('utf-8'),
#                 stdout=subprocess.DEVNULL,
#                 stderr=subprocess.DEVNULL  
#             )
#             self.get_logger().info(f'Audio saved to {tmp_path}')

#             if process.returncode != 0:
#                 self.get_logger().error("Something went wrong during piper synthesis...")
#                 return False

#             pygame.mixer.music.load(tmp_path)
#             pygame.mixer.music.set_volume(self._volume)
#             pygame.mixer.music.play()
#             self.get_logger().info('Playback started')

#             clock = pygame.time.Clock()
#             while pygame.mixer.music.get_busy():
#                 if self._cancelled.is_set():
#                     pygame.mixer.music.stop()
#                     self.get_logger().info('Playback interrupted by cancel')
#                     return False
#                 clock.tick(10)

#             self.get_logger().info('Playback finished successfully')
#             return True

#         finally:
#             try:
#                 pygame.mixer.music.stop()
#                 pygame.mixer.music.unload()
#             except Exception:
#                 pass
#             if os.path.exists(tmp_path):
#                 os.remove(tmp_path)
#                 self.get_logger().info(f'Temp file removed: {tmp_path}')

#     def _goal_callback(self, goal_request):
#         text_preview = goal_request.text[:50] + '...' if len(goal_request.text) > 50 else goal_request.text
#         self.get_logger().info(f'Goal received: "{text_preview}" [lang={goal_request.language}]')
#         return GoalResponse.ACCEPT

#     def _cancel_callback(self, goal_handle):
#         self.get_logger().info('Cancel requested — stopping playback')
#         self._cancelled.set()
#         try:
#             pygame.mixer.music.stop()
#         except Exception as e:
#             self.get_logger().warn(f'Could not stop mixer on cancel: {e}')
#         return CancelResponse.ACCEPT

#     def _execute_callback(self, goal_handle):
#         result = Speak.Result()
#         msg = goal_handle.request.text
#         lang = goal_handle.request.language or 'it'

#         if not msg or not msg.strip():
#             self.get_logger().warn('Goal received with empty text — aborting')
#             goal_handle.abort()
#             result.success = False
#             result.message = 'Empty text'
#             return result

#         self.get_logger().info(f'Executing TTS: "{msg}" [lang={lang}]')

#         with self._lock:
#             try:
#                 completed = self.speak(msg, lang)

#                 if not completed or self._cancelled.is_set():
#                     self.get_logger().info(f'TTS cancelled: "{msg}"')
#                     goal_handle.canceled()
#                     result.success = False
#                     result.message = 'Cancelled'
#                     return result

#                 self.get_logger().info(f'TTS succeeded: "{msg}"')
#                 goal_handle.succeed()
#                 result.success = True
#                 result.message = 'Speech completed successfully'

#             except Exception as e:
#                 self.get_logger().error(f'TTS failed: {e}', throttle_duration_sec=1.0)
#                 goal_handle.abort()
#                 result.success = False
#                 result.message = str(e)

#         return result


# def main(args=None):
#     rclpy.init(args=args)
#     node = TTSActionServer()
#     executor = MultiThreadedExecutor()
#     executor.add_node(node)
#     try:
#         executor.spin()
#     finally:
#         node.destroy_node()
#         rclpy.shutdown()


# if __name__ == '__main__':
#     main()


class TTSActionServer(Node):

    def __init__(self):
        super().__init__('tts_action_server')
        language = str(os.environ["DEMO_LANGUAGE"])

        self.declare_parameter('volume', 0.2)
        
        if language == "Italian":
            self.declare_parameter('model_path', '/ros2_ws/src/ari_tts_action_server/models/it_IT-paola-medium.onnx')
        elif language == "English":
            self.declare_parameter('model_path', '/ros2_ws/src/ari_tts_action_server/models/en_GB-cori-medium.onnx')
        else:
            raise Exception("The defined language variable is not defined correctly. Use ONLY Italian or English")
        self.declare_parameter('sounds_path', '/ros2_ws/src/ari_tts_action_server/sounds')

        sounds_path = self.get_parameter('sounds_path').value
        self._volume     = self.get_parameter('volume').value
        self.model_path  = self.get_parameter('model_path').value

        # Load the Piper voice once: spawning piper per sentence reloads the ONNX model (~1.8 s)
        t0 = time.monotonic()
        self._voice = PiperVoice.load(self.model_path)
        self.get_logger().info(f'Piper model loaded in {time.monotonic() - t0:.2f}s: {self.model_path}')

        self.add_on_set_parameters_callback(self._on_parameter_change)

        # Protects pygame calls — only one playback at a time
        self._playback_lock = threading.Lock()

        # Set by cancel_callback to interrupt the playback loop
        self._cancelled = threading.Event()

        # Reflects whether audio is currently playing (read by feedback loop)
        self._is_speaking = threading.Event()
        self.get_logger().info(f"Volume {self._volume}")
        try:
            pygame.mixer.init()
            self.get_logger().info('Pygame mixer initialized.')
        except Exception as e:
            self.get_logger().error(f'Failed to initialize mixer: {e}')

        self._action_server = ActionServer(
            self,
            Speak,
            'AriTTSSpeak',
            execute_callback=self._execute_callback,
            goal_callback=self._goal_callback,
            cancel_callback=self._cancel_callback,
            callback_group=ReentrantCallbackGroup()
        )

        self._sounds: dict = {}
        for name in ('success', 'failure'):
            path = os.path.join(sounds_path, f'{name}.ogg')
            if os.path.exists(path):
                self._sounds[name] = pygame.mixer.Sound(path)
                self.get_logger().info(f'Sound loaded: {name}')
            else:
                self.get_logger().warn(f'Sound file not found, skipping: {path}')

        self.create_subscription(
            String,
            'ari_play_sound',
            self._sound_callback,
            1
        )

        self._speaking_pub = self.create_publisher(Bool, '/ari/is_speaking', 1)

        self.get_logger().info('TTS Action Server ready.')

    def _sound_callback(self, msg: String):
        sound = self._sounds.get(msg.data)
        if sound:
            self.get_logger().info("Play sound")
            sound.play()
        else:
            self.get_logger().info("Sound not found")

    def _on_parameter_change(self, params):
        for param in params:
            if param.name == 'volume':
                if not (0.0 <= param.value <= 1.0):
                    return SetParametersResult(successful=False, reason='volume must be between 0.0 and 1.0')
                self._volume = param.value
                self.get_logger().info(f'Volume updated to {self._volume}')
        return SetParametersResult(successful=True)

    # ── goal / cancel ─────────────────────────────────────────────────────────

    def _goal_callback(self, goal_request):
        
        preview = goal_request.text[:50] + '...' if len(goal_request.text) > 50 else goal_request.text
        self.get_logger().info(f'Goal received "{preview}" [lang={goal_request.language}] - ARI speaking {self._is_speaking.is_set()}')

        if self._is_speaking.is_set():
            # reject goal
            self.get_logger().info(f"Goal rejected because ARI is speaking")
            return GoalResponse.REJECT
        
        # self.get_logger().info(f'Goal received: "{preview}" [lang={goal_request.language}]')
        return GoalResponse.ACCEPT

    def _cancel_callback(self, goal_handle):
        self.get_logger().info('Cancel requested — stopping playback.')
        self._cancelled.set()
        try:
            pygame.mixer.music.stop()
        except Exception as e:
            self.get_logger().warn(f'Could not stop mixer on cancel: {e}')
        return CancelResponse.ACCEPT

    # ── synthesis (blocking, runs in executor thread) ─────────────────────────

    def _synthesize(self, text: str, tmp_path: str) -> bool:
        """Synthesize the WAV file with the preloaded Piper voice. Returns True on success."""
        os.makedirs(os.path.dirname(tmp_path), exist_ok=True)
        try:
            t0 = time.monotonic()
            with wave.open(tmp_path, 'wb') as wav_file:
                self._voice.synthesize_wav(text, wav_file)
            self.get_logger().info(f'Piper synthesis: {time.monotonic() - t0:.2f}s for {len(text)} chars')
            return True
        except Exception as e:
            self.get_logger().error(f'Piper synthesis failed: {e}')
            return False

    # ── playback (non-blocking start, polled loop) ────────────────────────────

    def _play_audio(self, tmp_path: str) -> bool:
        """
        Load and start playback (non-blocking pygame call).
        Returns True when playback finishes naturally, False if cancelled.
        """
        pygame.mixer.music.load(tmp_path)
        pygame.mixer.music.set_volume(self._volume)
        pygame.mixer.music.play()          # non-blocking — returns immediately
        self._is_speaking.set()
        self._speaking_pub.publish(Bool(data=True)) 
        # self.get_logger().info('Playback started.')

        clock = pygame.time.Clock()
        while pygame.mixer.music.get_busy():
            if self._cancelled.is_set():
                pygame.mixer.music.stop()
                self._is_speaking.clear()
                # self.get_logger().info('Playback interrupted by cancel.')
                self._speaking_pub.publish(Bool(data=False))
                return False
            clock.tick(10)                 # poll at 10 Hz — yields the thread

        self._is_speaking.clear()
        self._speaking_pub.publish(Bool(data=False))
        # self.get_logger().info('Playback finished successfully.')
        return True

    # ── feedback publisher (runs in a daemon thread) ──────────────────────────

    def _feedback_loop(self, goal_handle, stop_event: threading.Event):
        rate_hz  = 2.0
        interval = 1.0 / rate_hz
        start    = time.monotonic()

        text      = goal_handle.request.text
        estimated = max(1.0, len(text) / 12.0)

        while not stop_event.is_set():
            elapsed  = time.monotonic() - start
            progress = float(min(0.99, elapsed / estimated))   # float32

            if self._is_speaking.is_set():
                status = 'speaking'
            elif elapsed / estimated < 0.15:
                status = 'synthesising'
            else:
                status = 'finishing'
                # self.get_logger().info('Playback finished.')

            feedback          = Speak.Feedback()
            feedback.progress = progress   # float32 
            feedback.status   = status     # string

            try:
                goal_handle.publish_feedback(feedback)
            except Exception:
                break

            time.sleep(interval)

    # ── execute callback ──────────────────────────────────────────────────────

    def _execute_callback(self, goal_handle):
        result  = Speak.Result()
        text    = goal_handle.request.text
        lang    = goal_handle.request.language or 'it'
        tmp_path = '/ros2_ws/src/tmp/tts_audio_file.wav'

        self.get_logger().info(f'Received text to say {goal_handle.request.text}')

        # ── validate ──────────────────────────────────────────────────────────
        if not text or not text.strip():
            self.get_logger().warn('Empty text — aborting.')
            goal_handle.abort()
            result.success = False
            result.message = 'Empty text'
            return result

        self.get_logger().info(f'Executing TTS: "{text[:50]}" [lang={lang}]')

        # ── reset state ───────────────────────────────────────────────────────
        self._cancelled.clear()
        self._is_speaking.clear()

        # ── start feedback thread ─────────────────────────────────────────────
        stop_feedback = threading.Event()
        feedback_thread = threading.Thread(
            target=self._feedback_loop,
            args=(goal_handle, stop_feedback),
            daemon=True
        )
        feedback_thread.start()

        # ── acquire playback lock (queue goals, don't drop them) ──────────────
        with self._playback_lock:
            try:
                # 1. Synthesise
                feedback_status_override = None
                ok = self._synthesize(text, tmp_path)

                if not ok:
                    stop_feedback.set()
                    goal_handle.abort()
                    result.success = False
                    result.message = 'Synthesis failed'
                    return result

                if self._cancelled.is_set():
                    stop_feedback.set()
                    goal_handle.canceled()
                    result.success = False
                    result.message = 'Cancelled before playback'
                    return result

                # 2. Play (non-blocking start, polled completion)
                completed = self._play_audio(tmp_path)

            except Exception as e:
                self.get_logger().error(f'TTS failed: {e}')
                stop_feedback.set()
                goal_handle.abort()
                result.success = False
                result.message = str(e)
                return result

            finally:
                # Always clean up the temp file
                try:
                    pygame.mixer.music.unload()
                except Exception:
                    pass
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)

        # ── stop feedback thread ──────────────────────────────────────────────
        stop_feedback.set()
        feedback_thread.join(timeout=1.0)

        # ── resolve goal ──────────────────────────────────────────────────────
        if not completed or self._cancelled.is_set():
            goal_handle.canceled()
            result.success = False
            result.message = 'Cancelled'
        else:
            goal_handle.succeed()
            result.success = True
            result.message = 'Speech completed successfully'

        return result


# ── main ──────────────────────────────────────────────────────────────────────

def main(args=None):
    rclpy.init(args=args)
    node     = TTSActionServer()
    executor = MultiThreadedExecutor()
    executor.add_node(node)
    try:
        executor.spin()
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
