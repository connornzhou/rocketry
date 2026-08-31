import cv2
from picamera2 import Picamera2
import apriltag

import globals.constants as const

# Grab a frame from Picamera2, turn it to grayscale, and detect AprilTags
# Takes a function as an argument to process the list of detected tags as a dict
def AprilDetect(initFunc=None, outputFunc=None):
    # Initialize the camera
    picam2 = Picamera2()
    # Configure for continuous video capture, using a common resolution for processing
    config = picam2.create_video_configuration(
        main={"size": const.RESOLUTION, "format": "RGB888"}
    )
    picam2.configure(config)
    picam2.start()

    # optionally initialize a socket or other resource
    socket = None
    if initFunc:
        socket = initFunc()

    # Initialize AprilTag detector (OpenCV contrib module is often used)
    # Note: You may need a specific installation of OpenCV with apriltag support
    # Alternatively, use the 'apriltag' library from the prerequisites (python wrapper for the C library)

    try:
        print("Starting continuous capture... Press 'ctrl-c' to exit.")
        detector = apriltag.apriltag("tag36h11")

        while True:
            # Capture the frame as a NumPy array
            frame = picam2.capture_array()

            # Convert the frame to grayscale for AprilTag detection (apriltag library requirement)
            gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)

            # Detect AprilTags
            results = detector.detect(gray)

            if outputFunc:
                if outputFunc(results, frame, socket):
                    break

    finally:
        # Release resources
        cv2.destroyAllWindows()
        picam2.stop()
        print("Camera stopped and resources released.")


def showOnly(results, frame, socket=None):
    for r in results:
        # extract the bounding box (x, y)-coordinates for the AprilTag
        # and convert each of the (x, y)-coordinate pairs to integers
        (ptA, ptB, ptC, ptD) = r["lb-rb-rt-lt"]
        id = r["id"]
        print(ptA, ptB, ptC, ptD, id)
        ptB = (int(ptB[0]), int(ptB[1]))
        ptC = (int(ptC[0]), int(ptC[1]))
        ptD = (int(ptD[0]), int(ptD[1]))
        ptA = (int(ptA[0]), int(ptA[1]))
        # draw the bounding box of the AprilTag detection
        cv2.line(frame, ptA, ptB, (0, 255, 0), 2)
        cv2.line(frame, ptB, ptC, (0, 255, 0), 2)
        cv2.line(frame, ptC, ptD, (0, 255, 0), 2)
        cv2.line(frame, ptD, ptA, (0, 255, 0), 2)
        # draw the center (x, y)-coordinates of the AprilTag
        (cX, cY) = (int(r["center"][0]), int(r["center"][1]))
        cv2.circle(frame, (cX, cY), 5, (0, 0, 255), -1)
    # show the output image after AprilTag detection
    cv2.imshow("Image", frame)
    if cv2.waitKey(25) & 0xFF == ord("q"):
        return True
    return False


# Helper function to pack results into JSON
def packJSON(r, frame=None):
    (ptA, ptB, ptC, ptD) = r["lb-rb-rt-lt"]
    id = r["id"]
    center = r["center"]
    message = {
        "id": id,
        "lb": {"x": ptA[0], "y": ptA[1]},
        "rb": {"x": ptB[0], "y": ptB[1]},
        "rt": {"x": ptC[0], "y": ptC[1]},
        "lt": {"x": ptD[0], "y": ptD[1]},
        "center": {"x": center[0], "y": center[1]},
    }
    return json.dumps(message).encode("utf-8")


import socket
import json


def initUDP():
    return socket.socket(socket.AF_INET, socket.SOCK_DGRAM)


# Function to serve results over UDP
def serveOverUDP(results, frame=None, socket=None):
    if socket:
        for r in results:
            message = packJSON(r, frame)
            for UDP_PORT in const.UDP_PORTS:
                socket.sendto(message, (const.UDP_IP, const.UDP_PORT))


# Function to save results to a file
def saveJsonToFile(results, frame, socket=None):
    message = packJSON(results, frame)
    with open(const.TELEMETRY_FILE, "wb") as f:
        f.write(message)
