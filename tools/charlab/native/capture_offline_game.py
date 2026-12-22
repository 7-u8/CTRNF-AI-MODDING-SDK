"""Capture only the CTR:NF game client for offline visual verification."""
import argparse
import ctypes
from ctypes import wintypes
from pathlib import Path

import win32gui
import win32ui
from PIL import Image, ImageGrab


def capture(path):
    matches = []

    def match(handle, items):
        title = win32gui.GetWindowText(handle)
        if win32gui.IsWindowVisible(handle) and 'Team Racing Nitro-Fueled' in title:
            items.append(handle)

    win32gui.EnumWindows(match, matches)
    if len(matches) != 1:
        raise RuntimeError(f'Expected a single CTR:NF game window, found {len(matches)}')
    handle = matches[0]
    _, _, width, height = win32gui.GetClientRect(handle)
    screen = win32gui.GetDC(handle)
    source = win32ui.CreateDCFromHandle(screen)
    memory = source.CreateCompatibleDC()
    bitmap = win32ui.CreateBitmap()
    bitmap.CreateCompatibleBitmap(source, width, height)
    memory.SelectObject(bitmap)
    try:
        print_window = ctypes.windll.user32.PrintWindow
        print_window.argtypes = (wintypes.HWND, wintypes.HDC, wintypes.UINT)
        print_window.restype = wintypes.BOOL
        image = None
        if print_window(handle, memory.GetSafeHdc(), 2):
            info = bitmap.GetInfo()
            size = info['bmWidth'], info['bmHeight']
            image = Image.frombuffer('RGB', size, bitmap.GetBitmapBits(True), 'raw', 'BGRX', 0, 1)
        black = ((0, 0), (0, 0), (0, 0))
        if (image is None or image.getextrema() == black) and win32gui.GetForegroundWindow() == handle:
            x, y = win32gui.ClientToScreen(handle, (0, 0))
            image = ImageGrab.grab(bbox=(x, y, x + width, y + height), all_screens=True).convert('RGB')
        if image is None or image.getextrema() == black:
            raise RuntimeError('The game window returned only black pixels')
        path.parent.mkdir(parents=True, exist_ok=True)
        image.thumbnail((1280, 720))
        image.save(path)
    finally:
        win32gui.DeleteObject(bitmap.GetHandle())
        memory.DeleteDC()
        win32gui.ReleaseDC(handle, screen)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output', type=Path)
    capture(p.parse_args().output)
