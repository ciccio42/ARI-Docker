```bash
# build and run
docker compose up --build
```
```bash
 docker run -it \
 --network host \
 --name ros1_ros2_bridge_container \
 -v ./src:/ros_ws/src \
 ros1_ros2_bridge
```