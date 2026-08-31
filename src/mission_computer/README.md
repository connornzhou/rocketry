# The mission computer has 5 parts.

The MAIN BOARD is the Raspberry Pi Zero 2 W. Dad had helped me solder on the 40pin header so we can attach the sensor board. I chooose this board, because there are a lot of public libraries on Github, so I can focus on designing the rocket without having to write everything from scratch.

The sensor board is the WaveShare Sense HAT (B) in the Pi Zero formfactor. It attaches to the 40pin header. The sense hat has an IMU and a barometric sensor. It gets power from the main board. Basic drivers are included.

The camera is a standard Pi Cam. It is 5 megapixels, but I think we are going to record the video at a much lower resolution.

Power comes from a PiSugar kit. It comes with a 3.7v LiIon battery. It provides both 5V and 3.3V power to the 40pin connector with spring loaded pins. This power module has a software interface to set charge limits and read charge level.

# launching the program

```
python3 mission.py
```

This is the main program. It calls everything else. There following threads are running in parallel

Orientation (orientation.py) is used to trigger recording video and telemetry. This is because the mission computer is armed when we put it together pre-launch. We usually have to stand in line for 10 minutes before lift off. We only want to record the flight. After power on, the computer waits for the rocket to be horizontal during assembly, and then vertical when the rocket is mounted on the launch stand. This starts the recording. Recording stops when the rocket is horizontal again when it lands after the flight.

The power entry module (pem.py) has an on-board clock. The clock has a backup (button cell) battery. We use this clock to set the correct time on every mission.

The IMU (imu.py) measures accleration and gyro. The gyro readings go to the orientation module to trigger recording. Accleration is recorded in the telemetry.

The altimeter (altimeter.py) measures relative barometric changes between launch and apogee. The data goes to telemetry. P.s. This sensor does not work well. The rocket's body is sealed too well for air to move freely. Also, the body is pressurized when the rocket motor deploys the parachute.

