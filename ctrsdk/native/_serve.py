"""The line to the character engine: one `ctrchar serve` process that lives as long as this Python does. call() sends a named operation with
JSON arguments and byte blobs, and gives back a JSON value and numpy arrays. `ctrchar serve ops` lists the operations."""
import atexit
import json
import struct
import subprocess
import threading

import numpy as np


class NativeError(ValueError):
    """the engine refused a call; the message says why"""


_process, _lock = None, threading.Lock()


def _open():
    global _process
    if _process is None or _process.poll() is not None:
        from ctrsdk import config
        _process = subprocess.Popen([config.engine(), 'serve'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    return _process


@atexit.register
def close():
    global _process
    if _process and _process.poll() is None:
        _process.stdin.close()
        _process.wait(10)
    _process = None


def _take(f, n):
    b = f.read(n)
    if len(b) != n:
        raise NativeError('ctrchar stopped in the middle of an answer; its message is above')
    return b


def call(op, args=None, *blobs):
    """-> (value, {name: array}). A blob is bytes or a little-endian array."""
    blobs = [b.tobytes() if isinstance(b, np.ndarray) else bytes(b) for b in blobs]
    head = json.dumps(dict(op=op, args=args or {}, blobs=[len(b) for b in blobs]), allow_nan=False).encode()
    with _lock:
        p = _open()
        try:
            p.stdin.write(struct.pack('<I', len(head)) + head)
            for b in blobs:
                p.stdin.write(b)
            p.stdin.flush()
        except OSError as e:
            raise NativeError('ctrchar stopped: %s' % e) from e
        f = p.stdout
        reply = json.loads(_take(f, struct.unpack('<I', _take(f, 4))[0]))
        arrays = {a['name']: np.frombuffer(_take(f, a['bytes']), a['dtype']).reshape(a['shape']) for a in reply.get('arrays', ())}
    if 'error' in reply:
        raise NativeError(reply['error'])
    return reply['ok'], arrays
