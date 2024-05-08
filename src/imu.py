import sys
from time import sleep
from icm20948 import ICM20948
from threading import Thread
from orientation import Orientation
import pprint

# gravity threshold
GRAVITY = 0.70


class IMU:
    def __init__(self):
        self.imu = ICM20948()
        self.interval = 0.1
        self.gyro = []
        self.accel = []
        self.mag = []
        self.stopped = True

    def start(self):
        self.stopped = False
        Thread(target=self._sample, args=()).start()
        while not self.have_data():
            sleep(0.1)
        return self

    def stop(self):
        self.stopped = True

    def _sample(self):
        while not self.stopped:
            self.mag = list(self.imu.read_magnetometer_data())
            ax, ay, az, gx, gy, gz = self.imu.read_accelerometer_gyro_data()
            self.accel = [ax, ay, az]
            self.gyro = [gx, gy, gz]
            sleep(self.interval)

    def set_interval(self, interval):
        self.interval = interval

    def have_data(self):
        return len(self.gyro) > 0 and len(self.accel) > 0 and len(self.mag) > 0

    def orientation(self):
        ret = Orientation.HORIZ
        if self.accel[0] > GRAVITY:
            ret = Orientation.VERT
        if self.accel[0] < -1 * GRAVITY:
            ret = Orientation.VERT
        return ret

    def get_accel(self):
        return self.accel

    def get_mag(self):
        return self.mag

    def __del__(self):
        self.stop()


def main():
    imu = IMU().start()
    imu.set_interval(0.02)

    while True:
        try:
            [ax, ay, az] = imu.accel
            [gx, gy, gz] = imu.gyro
            [x, y, z] = imu.mag
            s = """
     Accel: {:08.2f} {:08.2f} {:08.2f}
     Gyro:  {:08.2f} {:08.2f} {:08.2f}
     Mag:   {:08.2f} {:08.2f} {:08.2f}
     {:20s}""".format(
                ax, ay, az, gx, gy, gz, x, y, z, imu.orientation()
            )
            pprint.stat_print(s)
        except (KeyboardInterrupt):
            print("\n" * 5)
            imu.stop()
            break


if __name__ == "__main__":
    main()
