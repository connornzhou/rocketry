LINE_UP = "\033[1A"
LINE_CLEAR = "\x1b[2K"


def stat_print(s: str):
    lines = s.count("\n") + 1
    print(s)
    print(LINE_UP * lines, end=LINE_CLEAR)
