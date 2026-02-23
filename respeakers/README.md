# Respeaker ARI
# ROS2 Humble + ReSpeaker on Jetson Xavier NX

This guide explains how to verify the ReSpeaker connection, build the Dockerfile, and run the container with your `respeaker_ros2` package mounted as a volume.

---

## Prerequisites

- Jetson Xavier NX with JetPack 5.x installed
- Docker installed (`sudo apt install docker.io` if not already present)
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
docker build -t ros2-humble-respeaker:jetson -f Docker-Respeaker .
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
    -v /dev/bus/usb:/dev/bus/usb \
    -v /path/to/your/ros2_ws/src/respeaker_ros2:/ros2_ws/src/respeaker_ros2 \
    ros2-humble-respeaker:jetson \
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