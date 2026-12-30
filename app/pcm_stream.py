"""Read FFmpeg's streaming WAV output without seeking on the pipe."""
import struct


def read_exact(stream, count):
    data = stream.read(count)
    if len(data) != count:
        raise ValueError('Truncated WAV header')
    return data


def pcm_blocks(stream, block_bytes=262144):
    header = read_exact(stream, 12)
    if header[:4] != b'RIFF' or header[8:] != b'WAVE':
        raise ValueError('Expected RIFF WAV')
    format_ok = False
    while True:
        kind, size = struct.unpack('<4sI', read_exact(stream, 8))
        if kind == b'data':
            if not format_ok:
                raise ValueError('Missing PCM format')
            break
        if size > 16 * 1024 * 1024:
            raise ValueError('Unexpected WAV chunk size')
        chunk = read_exact(stream, size + (size & 1))
        if kind == b'fmt ':
            if len(chunk) < 16:
                raise ValueError('Invalid WAV format')
            codec, channels, rate, _, align, bits = struct.unpack('<HHIIHH', chunk[:16])
            if codec not in (1, 65534) or (channels, rate, align, bits) != (2, 44100, 4, 16):
                raise ValueError('Unexpected PCM format')
            format_ok = True
    while block := stream.read(block_bytes):
        if len(block) % 4:
            raise ValueError('Truncated PCM frame')
        yield block
