#!/usr/bin/python
# -*- coding:utf-8 -*-
from time import sleep
import smbus
from pprint import stat_print
from threading import Thread

# i2c address
LPS22HB_I2C_ADDRESS = 0x5C
#
LPS_ID = 0xB1
# Register
LPS_INT_CFG = 0x0B  # Interrupt register
LPS_THS_P_L = 0x0C  # Pressure threshold registers
LPS_THS_P_H = 0x0D
LPS_WHO_AM_I = 0x0F  # Who am I
LPS_CTRL_REG1 = 0x10  # Control registers
LPS_CTRL_REG2 = 0x11
LPS_CTRL_REG3 = 0x12
LPS_FIFO_CTRL = 0x14  # FIFO configuration register
LPS_REF_P_XL = 0x15  # Reference pressure registers
LPS_REF_P_L = 0x16
LPS_REF_P_H = 0x17
LPS_RPDS_L = 0x18  # Pressure offset registers
LPS_RPDS_H = 0x19
LPS_RES_CONF = 0x1A  # Resolution register
LPS_INT_SOURCE = 0x25  # Interrupt register
LPS_FIFO_STATUS = 0x26  # FIFO status register
LPS_STATUS = 0x27  # Status register
LPS_PRESS_OUT_XL = 0x28  # Pressure output registers
LPS_PRESS_OUT_L = 0x29
LPS_PRESS_OUT_H = 0x2A
LPS_TEMP_OUT_L = 0x2B  # Temperature output registers
LPS_TEMP_OUT_H = 0x2C
LPS_RES = 0x33  # Filter reset register


class Altimeter(object):
    def __init__(self, address=LPS22HB_I2C_ADDRESS):
        self.pressure = 0.0
        self.temperature = 0.0
        self.alt = 0.0
        self.stopped = True
        self.interval = 0.1
        # barometric pressure correction term
        self.correction = 0.0
        self._address = address
        self._bus = smbus.SMBus(1)
        self.reset_chip()  # Wait for reset to complete
        self._write_byte(
            LPS_CTRL_REG1, 0x02
        )  # Low-pass filter disabled , output registers not updated until MSB and LSB have been read , Enable Block Data Update , Set Output Data Rate to 0

    def start(self):
        self.stopped = False
        Thread(target=self._sample, args=()).start()
        # wait 1 sec to calm down
        sleep(1)
        return self

    def stop(self):
        self.stopped = True

    def _sample(self):
        while not self.stopped:
            self.sample_oneshot()
            u8Buf = [0, 0, 0]
            if (
                self._read_byte(LPS_STATUS) & 0x01 == 0x01
            ):  # a new pressure data is generated
                u8Buf[0] = self._read_byte(LPS_PRESS_OUT_XL)
                u8Buf[1] = self._read_byte(LPS_PRESS_OUT_L)
                u8Buf[2] = self._read_byte(LPS_PRESS_OUT_H)
                self.pressure = ((u8Buf[2] << 16) + (u8Buf[1] << 8) + u8Buf[0]) / 4096.0
            if (
                self._read_byte(LPS_STATUS) & 0x02 == 0x02
            ):  # a new temp data is generated
                u8Buf[0] = self._read_byte(LPS_TEMP_OUT_L)
                u8Buf[1] = self._read_byte(LPS_TEMP_OUT_H)
                self.temperature = ((u8Buf[1] << 8) + u8Buf[0]) / 100.0
            sleep(self.interval)

    def set_interval(self, interval):
        self.interval = interval

    def reset_chip(self):
        Buf = self._read_u16(LPS_CTRL_REG2)
        Buf |= 0x04
        self._write_byte(LPS_CTRL_REG2, Buf)  # SWRESET Set 1
        while Buf:
            Buf = self._read_u16(LPS_CTRL_REG2)
            Buf &= 0x04

    def sample_oneshot(self):
        Buf = self._read_u16(LPS_CTRL_REG2)
        Buf |= 0x01  # ONE_SHOT Set 1
        self._write_byte(LPS_CTRL_REG2, Buf)

    def _read_byte(self, cmd):
        return self._bus.read_byte_data(self._address, cmd)

    def _read_u16(self, cmd):
        LSB = self._bus.read_byte_data(self._address, cmd)
        MSB = self._bus.read_byte_data(self._address, cmd + 1)
        return (MSB << 8) + LSB

    def _write_byte(self, cmd, val):
        self._bus.write_byte_data(self._address, cmd, val)

    def get_imperial(self):
        psi = 0.0145 * self.pressure
        f = self.temperature * 9 / 5 + 32
        ft = self.alt * 3.281
        return psi, f, ft

    def read_data(self):
        return [self.pressure, self.temperature, self.calc_altitude()]

    # convert pressure to altitude per pvlib.atmosphere source code
    def calc_altitude(self):
        """
        Determine altitude from site pressure.

        Parameters
        ----------
        pressure : numeric
            Atmospheric pressure. [Pa]

        Returns
        -------
        altitude : numeric
            Altitude above sea level. [m]

        Notes
        ------
        The following assumptions are made

        ============================   ================
        Parameter                      Value
        ============================   ================
        Base pressure                  101325 Pa
        Temperature at zero altitude   288.15 K
        Gravitational acceleration     9.80665 m/s^2
        Lapse rate                     -6.5E-3 K/m
        Gas constant for air           287.053 J/(kg K)
        Relative Humidity              0%
        ============================   ================

        References
        -----------
        .. [1] "A Quick Derivation relating altitude to air pressure" from
           Portland State Aerospace Society, Version 1.03, 12/22/2004.
        """

        self.alt = (
            44331.5 - 4946.62 * (self.pressure * 100) ** (0.190263) - self.correction
        )
        return self.alt

    # preferably tied to IMU to set this only when horizontal
    def set_alt_correction(self):
        self.read_data()
        sleep(1)
        self.correction = self.alt


if __name__ == "__main__":
    print("\nPressure Sensor Test Program ...\n")
    alt = Altimeter().start()
    alt.set_alt_correction()
    while True:
        try:
            [pressure, temperature, altitude] = alt.read_data()
            s = "Pressure = {:10.2f} hPa , Temperature = {:10.1f} °C, Alt = {:10.1f} m".format(
                pressure, temperature, altitude
            )
            stat_print(s)
        except (KeyboardInterrupt):
            print("\n")
            alt.stop()
            break
