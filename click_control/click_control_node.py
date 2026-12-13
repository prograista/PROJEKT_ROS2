import cv2
import numpy as np
import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from sensor_msgs.msg import Image

WINDOW = 'click_control'


class ClickControl(Node):

    def __init__(self):
        super().__init__('click_control')
        self.declare_parameter('image_topic', '/camera/image_raw')
        self.declare_parameter('cmd_vel_topic', '/cmd_vel')
        self.declare_parameter('linear_speed', 0.2)
        self.declare_parameter('move_duration', 1.0)

        self.speed = self.get_parameter('linear_speed').value
        self.duration = self.get_parameter('move_duration').value
        image_topic = self.get_parameter('image_topic').value
        cmd_vel_topic = self.get_parameter('cmd_vel_topic').value

        self.cmd_pub = self.create_publisher(Twist, cmd_vel_topic, 10)
        self.create_subscription(Image, image_topic, self.on_image, qos_profile_sensor_data)
        self.create_timer(0.1, self.publish_cmd)

        self.frame = np.zeros((480, 640, 3), np.uint8)
        self.velocity = 0.0
        self.stop_at = None

        cv2.namedWindow(WINDOW, cv2.WINDOW_AUTOSIZE)
        cv2.setMouseCallback(WINDOW, self.on_mouse)
        self.get_logger().info(
            f'Klikaj w okno: gora = przod, dol = tyl ({image_topic} -> {cmd_vel_topic})')

    def on_image(self, msg):
        data = np.frombuffer(msg.data, np.uint8)
        if msg.encoding == 'bgr8':
            self.frame = data.reshape(msg.height, msg.step // 3, 3)[:, :msg.width].copy()
        elif msg.encoding == 'rgb8':
            rgb = data.reshape(msg.height, msg.step // 3, 3)[:, :msg.width]
            self.frame = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        elif msg.encoding == 'mono8':
            mono = data.reshape(msg.height, msg.step)[:, :msg.width]
            self.frame = cv2.cvtColor(mono, cv2.COLOR_GRAY2BGR)
        else:
            self.get_logger().warn(f'Nieobslugiwane kodowanie: {msg.encoding}', once=True)

    def on_mouse(self, event, x, y, flags, param):
        if event != cv2.EVENT_LBUTTONDOWN:
            return
        center = self.frame.shape[0] / 2
        if y < center:
            self.velocity = self.speed
        elif y > center:
            self.velocity = -self.speed
        else:
            return
        self.stop_at = self.get_clock().now().nanoseconds + int(self.duration * 1e9)
        self.get_logger().info(f'Klik ({x}, {y}) -> {"PRZOD" if self.velocity > 0 else "TYL"}')

    def publish_cmd(self):
        if self.stop_at is None:
            return
        cmd = Twist()
        if self.get_clock().now().nanoseconds >= self.stop_at:
            self.stop_at = None
            self.velocity = 0.0
        cmd.linear.x = self.velocity
        self.cmd_pub.publish(cmd)

    def render(self):
        img = self.frame.copy()
        h, w = img.shape[:2]
        cv2.line(img, (0, h // 2), (w, h // 2), (0, 255, 255), 2)
        cv2.putText(img, 'PRZOD', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.putText(img, 'TYL', (10, h - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        if self.velocity:
            state = 'JADE DO PRZODU' if self.velocity > 0 else 'JADE DO TYLU'
            cv2.putText(img, state, (w - 260, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                        (255, 255, 255), 2)
        cv2.imshow(WINDOW, img)

    def stop(self):
        self.cmd_pub.publish(Twist())


def main():
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    node = ClickControl()
    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.01)
            node.render()
            key = cv2.waitKey(20) & 0xFF
            if key in (27, ord('q')):
                break
            if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                break
    except KeyboardInterrupt:
        pass
    finally:
        node.stop()
        cv2.destroyAllWindows()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
