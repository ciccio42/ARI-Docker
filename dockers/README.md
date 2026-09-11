# Respeaker ARI
# ROS2 Humble + ReSpeaker on Jetson Xavier NX

This guide explains how to verify the ReSpeaker connection, build the Dockerfile, and run the container with your `respeaker_ros2` package mounted as a volume.

---

## Prerequisites

- ReSpeaker Mic Array connected via USB
- The `respeaker_ros2` package available in a local folder on the Jetson

---

## 1. Verify the ReSpeaker Connection

First, make sure the ReSpeaker is correctly recognized by the host system.

**Plug in the ReSpeaker via USB and check that the system detects it:**

```bash
lsusb | grep -i seeed
```

You should see output similar to:

```
Bus 001 Device 004: ID 2886:0018 SEEED Technology Inc. ReSpeaker 4 Mic Array (UAC1.0)
```

If nothing appears, try unplugging and reconnecting the device, then check again. You can also use `dmesg | tail -20` to inspect the kernel logs at the moment of connection.

**Install udev rules on the host** (required to access the USB device without root permissions):

```bash
sudo sh -c 'echo "SUBSYSTEM==\"usb\", ATTR{idVendor}==\"2886\", MODE=\"0666\", GROUP=\"plugdev\"" \
    > /etc/udev/rules.d/60-respeaker.rules'

sudo udevadm control --reload-rules
sudo udevadm trigger
```

**Verify that your user belongs to the `plugdev` group:**

```bash
groups $USER
```

If `plugdev` is not listed, add yourself to the group:

```bash
sudo usermod -aG plugdev $USER
# Log out and log back in for the change to take effect
```

**Verify the audio device** (the ReSpeaker also registers as an ALSA sound card):

```bash
arecord -l
```

You should see an entry like `ReSpeaker 4 Mic Array` among the available cards.

---

## 2. Build the Dockerfile

Navigate to the folder containing the `Dockerfile` and start the build.

```bash
cd /path/to/folder/with/dockerfile
```

**Build the image:**

```bash
cd /home/pal/ciro_tts/ARI-Docker
docker build -t ros2-humble-respeaker -f dockers/Docker-Respeaker .
cd dockers
docker build -t ros_bridge -f Docker-Bridge .
```

The build will take a few minutes because it:
- Downloads the ROS2 Humble base image (arm64)
- Installs system and Python dependencies
- Clones and builds the ReSpeaker node inside the internal workspace

**Verify the image was created successfully:**

```bash
docker images | grep ros2-humble-respeaker
```

---

## 3. Run the Container with the Package Mounted

The container is started by mounting the local folder containing your `respeaker_ros2` package, so that any code changes are immediately available inside the container without needing to rebuild the image.

**Expected local folder structure:**

```
/path/to/your/ros2_ws/
└── src/
    └── respeaker_ros2/
        ├── package.xml
        ├── setup.py (or CMakeLists.txt)
        └── ...
```

**Start the container:**

```bash
docker run -it --rm \
    --privileged \
    --network host \
    --name ros2-humble-respeaker \
    -v /dev:/dev \
    -v ./ARI-Docker/src:/ros2_ws/src \
    -v ./ARI-Docker/demo_utils:/demo_utils \
    -v /run/user/1000/pulse:/run/user/1000/pulse \
    -v /home/pal/.config/pulse/cookie:/root/.config/pulse/cookie \
    -e PULSE_SERVER=unix:/run/user/1000/pulse/native \
    -e XDG_RUNTIME_DIR=/run/user/1000 \
    ros2-humble-respeaker \
    bash
```

Replace `/path/to/your/ros2_ws/src/respeaker_ros2` with the actual path to the folder on your Jetson.

> **Note on `--privileged`:** this flag is required to allow the container to access USB devices. If you prefer a more restrictive approach, you can replace it with `--device /dev/bus/usb/001/004`, specifying the exact bus and device ID shown by `lsusb`.

---

### 3.1 Build the Mounted Package

Once inside the container, build your package:

```bash
cd /ros2_ws
colcon build --symlink-install --packages-select respeaker_ros2
source install/setup.bash
```

# Open a new shell
```bash
docker exec -it ros2-humble-respeaker bash
```

# Test External TTS

## Install 
```bash
sudo apt update && sudo apt install espeak-ng libespeak1
```

# Bridge
```bash
cd /home/pal/ciro_tts/ARI-Docker/respeakers
docker build -t ros_bridge -f Docker-Bridge .
docker run --rm \
            -it \
            --network=host \
            --privileged \
            -v /home/pal/ciro_tts/ARI-Docker/src:/ros2_ws/src  \
            -v /home/pal/ciro_tts/ARI-Docker/ros1_ws/src:/ros1_ws/src  \
            --name ros_bridge_container ros_bridge bash
```

# Launch Procedure

**Startup - Preliminaries**
```bash
# 1. Kill Rasa Server and useless ros-nodes (everything except head camera, eyes-controller, web-manager)
pkill -f rasa
rosnode kill /audio/respeaker_node /torso_back_camera/realsense2_camera /torso_back_camera/realsense2_camera_manager /torso_back_camera_node_doctor /torso_front_camera/realsense2_camera /torso_front_camera/realsense2_camera_manager /torso_front_camera_node_doctor /audio_from_tts_fdbk_node /eyes_from_tts_feedback_node /leds_from_tts_fdbk_node /motion_manager_from_tts_feedback_node /tts_server /hri_face_detect /hri_face_identification /hri_fullbody /hri_overlay_throttle /hri_person_manager /hri_visualization /welcome_demo /pal_laser_to_img_node /head_front_img_throttle
systemctl --user stop pulseaudio pulseaudio.socket
```

**Terminal 1**
```bash
cd ~/ciro_tts
rosparam delete /camera_topics && rosparam delete /head_topics
rosparam load /home/pal/ciro_tts/ARI-Docker/dockers/bridge.yaml
```

**Terminal 1**
```bash
# 2. Run ROS-Bridge
docker run --rm \
            -it \
            --net=host \
            --ipc=host \
            -v /home/pal/ciro_tts/ARI-Docker/src:/ros2_ws/demo_ari/src/ari_demo \
            -v /home/pal/ciro_tts/ARI-Docker/ros1_ws/src:/ros1_ws/src \
            --name ros_bridge_debug \
            ros_bridge_debug bash

cd /ros2_ws
source /opt/ros/foxy/setup.bash
colcon build --packages-select demo_launch # 1 bridge for camera_topics + 1 bridge for head_topics
source install/setup.bash 
# ros2 run ros1_bridge parameter_bridge camera_topics &
# ros2 run ros1_bridge parameter_bridge head_topics
export ROS_DOMAIN_ID=1
ros2 launch demo_launch run_bridges.launch.py 

# open a new terminal
docker exec -it ros_bridge_debug bash
cd /ros1_ws
source /opt/ros/noetic/setup.bash
catkin_make
source devel/setup.bash
export ROS_DOMAIN_ID=1
roslaunch ari_manager ari_manager.launch 
```

**Terminal 2**
```bash
# 3. Launch Respeaker
docker run -it --rm \
    --privileged \
    --net=host \
    --ipc=host \
    --name=ros2-humble-respeaker_debug \
    -v /dev:/dev \
    --device /dev/snd \
    -v ./ARI-Docker/src:/ros2_ws/src \
    -v ./ARI-Docker/demo_utils:/demo_utils \
    -v /home/pal/.config/pulse/cookie:/root/.config/pulse/cookie \
    -v /run/user/1000/pulse:/run/user/1000/pulse \
    -e PULSE_SERVER=unix:/run/user/1000/pulse/native \
    -e XDG_RUNTIME_DIR=/run/user/1000 \
    --group-add audio \
    ros2-humble-respeaker_debug \
    bash


docker run -it --rm --privileged --network host \
    --name ros2-humble-respeaker \
    --entrypoint bash \
    -v /dev:/dev \
    -v ./ARI-Docker/demo_utils:/demo_utils \
    -v /run/user/1000/pulse:/run/user/1000/pulse \
    -v /home/pal/.config/pulse/cookie:/root/.config/pulse/cookie \
    -e PULSE_SERVER=unix:/run/user/1000/pulse/native \
    -e XDG_RUNTIME_DIR=/run/user/1000 \
    -e DEMO_LANGUAGE=Italian \
    ros2-humble-respeaker




source /opt/ros/humble/setup.bash
colcon build
source install/setup.bash
export ROS_DOMAIN_ID=1 
ros2 launch respeaker_ros2 tts_launch.launch.py volume:=5.0 # Respeaker + Mapping + TTS Action Server
```


# Note
Inside container:
- *ros1_ws*: eye controller
- *ros2_ws*: launch ros1_bridge in demo_launchmain.py

# Note for WI-FI Conncetion
Command to install nmcli:
- sudo apt update && sudo apt install network-manager

Commands to check the connection:
- nmcli dev status
- nmcli dev wifi list

Commands to restart the connection manager:
- sudo dhclient -r && sudo dhclient wlan0
- sudo systemctl restart NetworkManager
- nmcli dev wifi list --rescan yes

Commands to connect/disconnect to a wi-fi network:
- sudo nmcli dev wifi connect "MiviaLab" bssid CC:40:D0:A1:89:DE password '2018!Mivialab'
- sudo nmcli con down "MiviaLab"

Command to check the IP address assigned by the network
- nmcli dev show wlan0 | grep IP4.ADDRESS