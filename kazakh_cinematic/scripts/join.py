"""Join finished shots into one MP4.   python scripts/join.py OUT shot01 shot02 ... endcard

Sound comes from the uncompressed mixes in audio/, so it is only encoded once. Every shot is
brought to the same loudness and its sound is cut or padded to the exact picture length, so
lip sync cannot drift over the film.
"""
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
TARGET, MAX_GAIN = -16.0, 4.0
AS_MIXED = ('shot28',)                          # the title hit is mixed softer on purpose: do not lift it back


def frames(p):
    """Number of picture frames (the film runs at 24 fps)."""
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'json', p],
                       check=True, capture_output=True, text=True)
    return int(json.loads(r.stdout)['streams'][0]['nb_read_packets'])


def gain(p):
    """dB that brings this shot to TARGET; quiet shots are lifted by MAX_GAIN at most."""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], check=True, capture_output=True, text=True)
    lufs = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr)[-1])
    return max(-MAX_GAIN, min(MAX_GAIN, TARGET - lufs))


def main(out, names):
    paths = [str(ROOT / f'final/{s}_test.mp4') for s in names]
    mixes = [str(ROOT / f'audio/{s}_mix.wav') for s in names]
    n = len(names)
    chains, pads = [], ''
    for i, p in enumerate(paths):
        sec, g = frames(p) / 24, 0. if names[i] in AS_MIXED else gain(mixes[i])
        print(f'{names[i]:8} {sec:6.3f} s  {g:+.1f} dB')
        chains.append(f'[{i}:v]fps=24,setsar=1,setpts=PTS-STARTPTS[v{i}]')
        chains.append(f'[{n + i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g:.2f}dB,alimiter=limit=0.84:level=0,apad,atrim=0:{sec:.6f},asetpts=PTS-STARTPTS[a{i}]')
        pads += f'[v{i}][a{i}]'
    graph = ';'.join(chains) + f';{pads}concat=n={n}:v=1:a=1[v][a]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *sum((['-i', p] for p in paths + mixes), []), '-filter_complex', graph, '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], check=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
