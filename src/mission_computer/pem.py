import socket
from tabulate import tabulate

# list of commands
# b'get battery'
# b'get battery_i'
# b'get battery_v'
# b'get model'
# b'get battery_led_amount'
# b'get battery_power_plugged'
# b'get battery_charging_range'
# b'get battery_allow_charging'
# b'get rtc_time'
# b'get rtc_alarm_enabled'
# b'get rtc_alarm_time'
# b'get alarm_repeat'
# b'get button_enable'
# b'get button_shell'
# b'get safe_shutdown_level'
# b'get safe_shutdown_delay'
# b'rtc_pi2rtc'
# b'rtc_rtc2pi'
# b'rtc_web'
# b'rtc_alarm_set'
# b'rtc_alarm_disable'
# b'set_button_enable'
# b'set_button_shell'
# b'set_safe_shutdown_level'
# b'set_safe_shutdown_delay'
# b'set_battery_charging_range'


cmd = {}
cmd[b"get battery"] = "battery level % battery: [number]"
cmd[b"get battery_i"] = "BAT current in A        battery_i: [number]"
cmd[b"get battery_v"] = "BAT votage in V battery_v: [number]"
cmd[b"get model"] = "pisugar model   model: PiSugar 2"
cmd[
    b"get battery_led_amount"
] = "charging led amount (2 is for new model) battery_led_amount: [2|4]"
cmd[
    b"get battery_power_plugged"
] = "charging usb plugged (new model only)   battery_power_plugged: [true|false]"
cmd[
    b"get battery_charging_range"
] = "charging range restart_point% stop_point% (new model only)  battery_charging_range: [number, number]"
cmd[
    b"get battery_allow_charging"
] = "whether charging is allowed when usb is plugged (new model only)        battery_allow_charging: [true|false]"
cmd[b"get rtc_time"] = "rtc clock rtc_time: [ISO8601 time string]"
cmd[
    b"get rtc_alarm_enabled"
] = "rtc wakeup alarm enable rtc_alarm_enabled: [true|false]"
cmd[
    b"get rtc_alarm_time"
] = "rtc wakeup alarm time   rtc_alarm_time: [ISO8601 time string]"
cmd[
    b"get alarm_repeat"
] = "rtc wakeup alarm repeat in weekdays (127=1111111)       alarm_repeat: [number]"
cmd[
    b"get button_enable"
] = "custom button enable status     button_enable: [single|double|long] [true|false]"
cmd[
    b"get button_shell"
] = "shell script when button is clicked     button_shell: [single|double|long] [shell]"
cmd[
    b"get safe_shutdown_level"
] = "auto shutdown level     safe_shutdown_level: [number]"
cmd[
    b"get safe_shutdown_delay"
] = "auto shutdown delay     safe_shutdown_delay: [number]"
cmd[b"rtc_pi2rtc"] = "sync time pi => rtc"
cmd[b"rtc_rtc2pi"] = "sync time rtc => pi"
cmd[b"rtc_web"] = "sync time web => rtc & pi"
cmd[
    b"rtc_alarm_set"
] = "set rtc wakeup alarm    rtc_alarm_set [ISO8601 time string] [repeat]"
cmd[b"rtc_alarm_disable"] = "disable rtc wakeup alarm"
cmd[
    b"set_button_enable"
] = "auto shutdown level %   set_button_enable [single|double|long] [0|1]"
cmd[
    b"set_button_shell"
] = "auto shutdown level     safe_shutdown_level [single|double|long] [shell]"
cmd[
    b"set_safe_shutdown_level"
] = "set auto shutdown level %       safe_shutdown_level [number]"
cmd[
    b"set_safe_shutdown_delay"
] = "set auto shutdown delay in second       safe_shutdown_delay [number]"
cmd[
    b"set_battery_charging_range"
] = "set charging range      set_battery_charging_range [number, number]"


class PEM:
    def __init__(self):
        self.host = "127.0.0.1"
        self.port = 8423

    def send_cmd(self, cmds):
        ret = []
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect((self.host, self.port))
            for c in cmds:
                s.sendall(c)
                ret.append(s.recv(1024).decode())
            s.close()
        except:
            pass
        return ret

    def help(self):
        table = []
        for k in cmd:
            table.append([k, cmd[k]])
        print(tabulate(table, headers=["COMMAND", "DESCRIPTION"]))

    def get_commands(self):
        for k in cmd:
            print("{}".format(k))

    def get_all_stats(self):
        cmds = [
            b"get battery",
            b"get battery_i",
            b"get battery_v",
            b"get model",
            b"get battery_led_amount",
            b"get battery_power_plugged",
            b"get battery_charging_range",
            b"get battery_allow_charging",
            b"get rtc_time",
            b"get rtc_alarm_enabled",
            b"get rtc_alarm_time",
            b"get safe_shutdown_level",
            b"get safe_shutdown_delay",
        ]
        ret = self.send_cmd(cmds)
        for r in ret:
            print(r, end="")

    def get_battery(self):
        cmd = [b"get battery"]
        ret = self.send_cmd(cmd)[0].split(":")[1]
        return float(ret)

    def get_ts(self):
        cmd = [b"get rtc_time"]
        ret = self.send_cmd(cmd)[0].split(":")
        name = "{}_{}_{}".format(ret[1].strip(), ret[2], ret[3])
        return name

    def sync2rtc(self):
        cmd = [b"rtc_rtc2pi"]
        ret = self.send_cmd(cmd)[0]
        return ret


def main():
    p = PEM()
    p.help()
    print("==================")
    p.get_all_stats()
    print("==================")
    print("{}".format(p.get_battery()))
    print(p.get_ts())


if __name__ == "__main__":
    main()
