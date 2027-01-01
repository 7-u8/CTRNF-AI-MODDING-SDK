"""Game textures (IGZ igImage2, every mip). Pictures are numpy uint8 (h, w, 4) in the stored row order: interface pictures
are stored bottom row first."""
import numpy as np

from ._serve import NativeError, call


class Texture:
    def __init__(self, data):
        self.data = bytes(data)
        i = call('render.texture_info', None, self.data)[0]
        self.w, self.h, self.mips, self.format_name = i['w'], i['h'], i['mips'], i['format']
        self.fmt = self.format_name

    def supported(self):
        return self.format_name is not None

    def decode(self):
        return call('render.texture', None, self.data)[1]['rgba'].copy()

    def with_image(self, rgba):
        """-> the file with this picture (the texture's own size) in all its mips"""
        rgba = np.asarray(rgba)
        if rgba.dtype != np.uint8 or rgba.shape != (self.h, self.w, 4):
            raise NativeError('texture picture must be uint8 %dx%dx4, got %s %s' % (self.h, self.w, rgba.dtype, rgba.shape))
        return call('render.encode', None, self.data, np.ascontiguousarray(rgba))[1]['file'].tobytes()

    def with_constant(self, rgba):
        return self.with_image(np.full((self.h, self.w, 4), rgba, np.uint8))
