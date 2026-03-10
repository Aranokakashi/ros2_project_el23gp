import threading
import sys, time
import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, Vector3
from sensor_msgs.msg import Image
from cv_bridge import CvBridge, CvBridgeError
from rclpy.exceptions import ROSInterruptException
import signal
class colourIdentifier(Node):

    def __init__(self):
        super().__init__('cI')

        # Initialise CvBridge
        self.bridge = CvBridge()

        # Subscribe to camera topic
        self.subscription = self.create_subscription(
            Image,
            'camera/image_raw',
            self.callback,
            10
        )

        # HSV sensitivity
        self.sensitivity = 10

        # Create window ONCE
        cv2.namedWindow('camera_Feed', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('camera_Feed', 320, 240)

    def callback(self, data):
        try:
            # Convert ROS image → OpenCV
            cv_image = self.bridge.imgmsg_to_cv2(data, "bgr8")

            # Convert BGR → HSV
            hsv_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)

            # GREEN range
            hsv_green_lower = np.array([60 - self.sensitivity, 100, 100])
            hsv_green_upper = np.array([60 + self.sensitivity, 255, 255])
            green_mask = cv2.inRange(hsv_image, hsv_green_lower, hsv_green_upper)

            # RED range (around 0 degrees)
            hsv_red_lower = np.array([0, 100, 100])
            hsv_red_upper = np.array([10, 255, 255])
            red_mask = cv2.inRange(hsv_image, hsv_red_lower, hsv_red_upper)

            # BLUE range
            hsv_blue_lower = np.array([120 - self.sensitivity, 100, 100])
            hsv_blue_upper = np.array([120 + self.sensitivity, 255, 255])
            blue_mask = cv2.inRange(hsv_image, hsv_blue_lower, hsv_blue_upper)

            # Combine masks
            rg_mask = cv2.bitwise_or(green_mask, red_mask)
            rgb_mask = cv2.bitwise_or(rg_mask, blue_mask)

            # Apply mask correctly
            filtered_img = cv2.bitwise_and(cv_image, cv_image, mask=rgb_mask)

            # Show filtered result
            cv2.imshow('camera_Feed', filtered_img)
            cv2.waitKey(3)

        except CvBridgeError as e:
            self.get_logger().error(f"Conversion failed: {e}")
            
def main():

    def signal_handler(sig, frame):
        rclpy.shutdown()
    # Instantiate your class
    # And rclpy.init the entire node
        rclpy.init(args=None)
        cI = colourIdentifier()


        signal.signal(signal.SIGINT, signal_handler)
        thread = threading.Thread(target=rclpy.spin, args=(cI,), daemon=True)
        thread.start()