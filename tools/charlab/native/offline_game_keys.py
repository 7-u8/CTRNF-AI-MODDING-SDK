"""Send the port's documented keyboard controls to its window during offline QA."""
import argparse
import time

import win32api
import win32con
import win32gui


KEYS = {'SPACE': 32, 'ENTER': 13, 'SHIFT': 160, **{c: ord(c) for c in 'WASDIJKLQERF123ZC'}}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('keys', nargs='+', choices=list(KEYS))
    cli.add_argument('--hold', type=float, default=.18)
    args = cli.parse_args()
    windows = []

    def find(handle, result):
        if 'Team Racing Nitro-Fueled' in win32gui.GetWindowText(handle) and win32gui.IsWindowVisible(handle):
            result.append(handle)

    win32gui.EnumWindows(find, windows)
    if len(windows) != 1:
        raise RuntimeError(f'Expected the offline CTR:NF window, found {len(windows)}')
    window = windows[0]
    for key in args.keys:
        virtual = KEYS[key]
        scan = win32api.MapVirtualKey(virtual, 0) << 16
        win32gui.PostMessage(window, win32con.WM_KEYDOWN, virtual, scan | 1)
        time.sleep(args.hold)
        win32gui.PostMessage(window, win32con.WM_KEYUP, virtual, scan | 0xC0000001)
        time.sleep(.16)
