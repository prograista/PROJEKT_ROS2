FROM ros:lyrical-ros-base

RUN apt-get update && apt-get install -y --no-install-recommends \
        ros-lyrical-image-publisher \
        ros-lyrical-robot-state-publisher \
        ros-lyrical-rviz2 \
        ros-lyrical-turtlebot3-fake-node \
        python3-opencv \
        python3-numpy \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /ros2_ws
COPY . src/click_control
RUN . /opt/ros/lyrical/setup.sh && colcon build

ENTRYPOINT ["bash", "-c", "source /ros2_ws/install/setup.bash && exec ros2 launch click_control click_control.launch.py \"$@\"", "--"]
