import math

import cv2
import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import Image


class CameraSim(Node):

    def __init__(self):
        super().__init__('camera_sim')
        self.declare_parameter('width', 640)
        self.declare_parameter('height', 480)
        self.declare_parameter('fps', 15.0)

        self.width = self.get_parameter('width').value
        self.height = self.get_parameter('height').value
        fps = self.get_parameter('fps').value

        self.pub = self.create_publisher(Image, '/camera/image_raw', 1)
        self.create_timer(1.0 / fps, self.publish_frame)
        self.background = self.make_background()
        self.t = 0.0
        self.dt = 1.0 / fps

    def make_background(self):
        ramp = np.linspace(40, 110, self.height, dtype=np.uint8)
        bg = np.repeat(ramp[:, None], self.width, axis=1)
        bg = cv2.merge([bg, (bg * 0.8).astype(np.uint8), (bg * 0.6).astype(np.uint8)])
        for x in range(0, self.width, 40):
            cv2.line(bg, (x, 0), (x, self.height), (70, 70, 70), 1)
        for y in range(0, self.height, 40):
            cv2.line(bg, (0, y), (self.width, y), (70, 70, 70), 1)
        return bg

    def publish_frame(self):
        self.t += self.dt
        frame = self.background.copy()
        cx = int(self.width / 2 + self.width / 3 * math.sin(self.t * 0.7))
        cy = int(self.height / 2 + self.height / 4 * math.sin(self.t * 1.3))
        cv2.circle(frame, (cx, cy), 30, (0, 140, 255), -1)
        noise = np.random.randint(0, 12, frame.shape, dtype=np.uint8)
        frame = cv2.add(frame, noise)

        msg = Image()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'camera'
        msg.height = self.height
        msg.width = self.width
        msg.encoding = 'bgr8'
        msg.step = self.width * 3
        msg.data = frame.tobytes()
        self.pub.publish(msg)


def main():
    rclpy.init()
    node = CameraSim()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
