"""Free tile runs and projection samples pinned to Horizons MVS, bank C4."""
import numpy as np,struct,hashlib
sha=lambda a:hashlib.sha256(a).hexdigest()
def ink(rgb):
 r,g,b=((int(c)*31+127)//255 for c in rgb)
 return (r&1)<<14|(g&1)<<13|(b&1)<<12|(r>>1)<<8|(g>>1)<<4|(b>>1)
def be(*args):return struct.pack('>'+'H'*len(args),*[int(i)&65535 for i in args])
def encode(tiles):
    halves = tiles[:, :, ::-1].reshape(-1, 16, 2, 8).transpose(0, 2, 1, 3)
    return np.stack([np.packbits((halves >> bit) & 1, axis=3)[:, :, :, 0]
                     for bit in (0, 2, 1, 3)], axis=-1).tobytes()
def decode(data):
    raw = np.frombuffer(data, 'u1').reshape(-1, 2, 16, 4)
    planes = np.unpackbits(raw[..., None], axis=-1)
    pixels = planes[:, :, :, 0] + 4*planes[:, :, :, 1] + 2*planes[:, :, :, 2] + 8*planes[:, :, :, 3]
    return pixels.transpose(0, 2, 1, 3).reshape(-1, 16, 16)[:, :, ::-1]
knots=[(0, 4), (48, 4), (68, 3), (86, 2), (96, 2), (108, 1), (122, 1), (136, 2), (148, 3), (164, 4), (1952, 4)]
def lanes(x):
 k,v=map(np.asarray,zip(*knots));u=np.interp(x,k,np.arange(len(k)))
 f=u%1
 return np.interp(u//1+f*f*(3-2*f),np.arange(len(v)),v)

width=[255.9375, 213.75, 184.0, 161.5, 143.875, 129.75, 118.1875, 108.4375, 100.25, 93.1875, 87.0, 81.625, 76.875, 72.6875, 68.875, 65.4375, 62.375, 59.5625, 57.0, 54.625, 52.4375, 50.4375, 48.625, 46.875, 45.25, 43.75, 42.375, 41.0625, 39.8125, 38.625, 37.5625, 36.5, 35.5]
depth=[95, 85, 78, 73, 69, 66, 63, 61, 59, 57, 56, 55, 54, 53, 52, 51, 50, 50, 49, 49, 48, 48, 47, 47, 46, 46, 46, 46, 45, 45, 45, 44, 44]
runs=[(284144, 284440), (284477, 284655), (289654, 289690), (290319, 290469), (290553, 290759), (293905, 294048), (298012, 298176), (303149, 303302), (303454, 303733), (303874, 304326), (305055, 305250)]
