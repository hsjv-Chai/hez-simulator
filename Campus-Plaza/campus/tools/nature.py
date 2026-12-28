"""Bake single-channel near-field materials from the campus PBR sources."""
import numpy as np

from render import CAMPUS, script

tools = script('textures')
source = tools.ROOT / 'Campus-3D/textures'


def details(material, size):
    def read(channel):
        image = tools.read(source / f'{material}_{channel}.jpg')
        return tools.resize(image, size).astype('f')

    # The model already supplies the tint and the outdoor lighting. Retain
    # the small-scale albedo and fold crevice detail from the normal map
    # into the same sample, so there is no second texture fetch at runtime.
    color = read('color') @ np.array([.24, .64, .12], dtype='f')
    normal = read('nor') - 128
    return color + normal @ np.array([-.30, .23, .32], dtype='f')


def write(name, signal):
    # Mid-grey is neutral, also after the GPU averages distant mip levels.
    signal = (signal - signal.mean()) / signal.std()
    # Keep small highlights and cracks in range. The material shader
    # restores this 28-level standard deviation at the point of use.
    level = np.rint(np.clip(signal * 28 + 127.5, 0, 255)).astype('uint8')
    tools.write(CAMPUS / 'assets' / f'{name}-hd.webp', np.repeat(level[:, :, None], 3, axis=2), 64)


if __name__ == '__main__':
    write('bark', details('japanese_camphor_bark', 1024))
    write('grass', details('leafy_grass', 768) + .78 * details('grass_ground', 768))
