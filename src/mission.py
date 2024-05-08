from enum import Enum
from time import sleep, time
from datetime import datetime
from statemachine import StateMachine, State
from picamera import PiCamera

from imu import IMU
from altimeter import Altimeter
from pem import PEM
from logger import Logger
from orientation import Orientation as Orien


TIME_THRESH = 10
LINE_UP = "\033[1A"
LINE_CLEAR = "\x1b[2K"


class Mission(StateMachine):

    idle = State(initial=True)
    launch = State()
    recovery = State()

    mounted = idle.to(idle, unless="vertical") | idle.to(launch, cond="vertical")
    recover = launch.to(launch, unless="horizontal") | launch.to(
        recovery, cond="horizontal"
    )
    servicing = recovery.to(recovery, unless="stable") | recovery.to(
        idle, cond="stable"
    )

    cycle = mounted | recover | servicing

    def __init__(self):
        self.ts = time()
        self.orien = Orien.HORIZ
        super().__init__()

    def stable(self):
        return time() - self.ts > TIME_THRESH

    def vertical(self):
        up = self.orien == Orien.VERT
        return up and self.stable()

    def horizontal(self):
        flat = self.orien == Orien.HORIZ
        return flat and self.stable()

    def update(self, orien):
        # return on no change
        if orien == self.orien:
            return

        # update and reset timer
        self.orien = orien
        self.ts = time()

    def before_cycle(self, event: str, source: State, target: State, message: str = ""):
        if source.id == "launch" and target.id == "recovery":
            self.ts = time()


def main():
    interval = 0.1
    # initialize sensors
    imu = IMU().start()
    pem = PEM()
    alt = Altimeter().start()
    cam = PiCamera()

    # calibrate sensors
    cam.vflip = True  # flip image
    alt.set_alt_correction()  # normalize barometric pressure at rest altitude

    # set sensor update rate
    imu.set_interval(interval)
    alt.set_interval(interval)

    # sync Pi to RTC
    print(pem.sync2rtc())
    print(datetime.now())

    # start logger and mission
    log = Logger()
    log.set_interval(interval)
    mission = Mission()

    cstate = "idle"
    print("In IDLE state, safe to service rocket.")
    variable_sleep = 1.0

    while True:
        try:
            orien = imu.orientation()
            mission.update(orien)
            mission.send("cycle")
        except (KeyboardInterrupt):
            return

        if mission.launch.is_active and cstate != "launch":
            variable_sleep = 0.1
            print("Entering LAUNCH state, capturing telemetry. ")
            ### activate telemetry here
            # use timestamp as file name
            ts = pem.get_ts()
            telemetry = "/home/zhouleon/data/{}.csv".format(ts)
            video = "/home/zhouleon/data/{}.h264".format(ts)
            cam.start_recording(video)
            log.start_logging(telemetry, [imu.get_accel, imu.get_mag, alt.read_data])
            cstate = "launch"

        elif mission.recovery.is_active and cstate != "recovery":
            # power save mode
            variable_sleep = 1.0
            print("Flight has ended...                         ")
            cstate = "recovery"

        elif mission.idle.is_active and cstate != "idle":
            # power save mode
            variable_sleep = 1.0
            print("Entering IDLE state, safe to service rocket.")
            ### stop telemetry here
            cam.stop_recording()
            log.stop_logging()
            cstate = "idle"

        sleep(variable_sleep)


if __name__ == "__main__":
    main()
    print("flight ended...")
