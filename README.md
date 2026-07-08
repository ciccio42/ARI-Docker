```bash
docker compose up --build
```

```bash
ffmpeg -y -f alsa -i default -f v4l2 -i /dev/video0 -acodec aac -strict -2 -ac 1 -b:a 64k -vcodec libx264 -b:v 300k -r 30 -g 30 provola.mp4
```

```bash
pkill -f rasa
```

```bash
rosnode kill /audio/respeaker_node /torso_back_camera/realsense2_camera /torso_back_camera/realsense2_camera_manager /torso_back_camera_node_doctor /torso_front_camera/realsense2_camera /torso_front_camera/realsense2_camera_manager /torso_front_camera_node_doctor /audio_from_tts_fdbk_node /eyes_from_tts_feedback_node /leds_from_tts_fdbk_node /motion_manager_from_tts_feedback_node /tts_server /hri_face_detect /hri_face_identification /hri_fullbody /hri_overlay_throttle /hri_person_manager /hri_visualization /welcome_demo
```