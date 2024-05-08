from threading import Thread
from time import sleep, time


class Logger:
    def __init__(self):
        self.logfile = None
        self.enable_logging = False
        self.interval = 0.1
        self.srcs = []

    # log to file
    def start_logging(self, fn, srcs):
        try:
            self.logfile = open(fn, "w", buffering=16384)
        except:
            # raise no error. Logging is not critical. Always complete the mission.
            return
        self.enable_logging = True
        self.srcs = srcs
        Thread(target=self.do_log, args=()).start()
        return

    def do_log(self):
        while self.enable_logging:
            text = "{},".format(time())
            # iterate over all fields of all sources
            for src in self.srcs:
                outputs = src()  # returns list
                for out in outputs:
                    text += "{},".format(out)
            # replace last comma w/ newline
            text = text[:-1] + "\n"
            self.logfile.write(text)
            # collect 100Hz
            sleep(self.interval)

        if not self.logfile == None:
            self.logfile.close()

    # stopp logging
    def stop_logging(self):
        self.enable_logging = False

    def set_interval(self, interval):
        self.interval = interval
