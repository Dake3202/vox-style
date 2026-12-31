"""Join finished shots into one MP4.   python scripts/join.py OUT shot01 shot02 ... endcard"""
import pathlib
import subprocess
import sys

F = pathlib.Path(__file__).resolve().parents[1] / 'final'
names = sys.argv[2:]
n = len(names)
pads = ''.join(f'[{i}:v][{i}:a]' for i in range(n))
subprocess.run(['ffmpeg', '-v', 'error', '-y', *sum((['-i', str(F / f'{s}_test.mp4')] for s in names), []), '-filter_complex', f'{pads}concat=n={n}:v=1:a=1[v][a]',
                '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', sys.argv[1]], check=True)
