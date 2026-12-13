# PROJEKT_ROS2

Sterowanie TurtleBot3 kliknięciem w obraz z kamery. Klik nad środkiem obrazu: robot jedzie do przodu. Pod środkiem: do tyłu.

ROS 2 Lyrical, Ubuntu 26.04, robot symulowany w RViz.

## Instalacja

```bash
sudo apt install ros-lyrical-image-publisher ros-lyrical-turtlebot3-fake-node \
    ros-lyrical-robot-state-publisher ros-lyrical-rviz2 python3-opencv
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
git clone https://github.com/prograista/PROJEKT_ROS2.git
cd ~/ros2_ws && colcon build
source install/setup.bash
```

## Uruchomienie

```bash
ros2 launch click_control click_control.launch.py
```

| Argument | Domyślnie |
|---|---|
| `video_device` | `/dev/video0` |
| `rviz` | `true` |

## Docker

```bash
./run.sh
```

Buduje obraz i uruchamia całość. Kamera i GPU są przekazywane, jeśli istnieją.

## Węzeł `click_control_node`

| | |
|---|---|
| Subskrybuje | `/camera/image_raw` |
| Publikuje | `/cmd_vel` (`geometry_msgs/Twist`) |
| Parametry | `linear_speed` = 0.2, `move_duration` = 1.0 |

## Autorzy

Norbert Mielcarek(norbikowaty), Bartosz Maciejewski(prograista)

## Źródła

Model TurtleBot3 Burger (URDF, meshe, konfiguracja RViz) pochodzi z [turtlebot3_simulations](https://github.com/ROBOTIS-GIT/turtlebot3_simulations) (ROBOTIS, Apache-2.0).
