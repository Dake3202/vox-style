# vox-style

A fast-cut, Vox-style explainer video about Astana, in Kazakh. It is drawn in HTML, rendered frame by frame in Chromium and assembled with ffmpeg.

| Output | Size | Length |
| --- | --- | --- |
| `astana_vox_45s.mp4` | 1920×1080 | 45 s |
| `astana_vox_9x16.mp4` | 1080×1920, with a closing call to action | 49.5 s |

## Build

Needs Python 3 with NumPy and Pillow, Node.js with Playwright and its Chromium, and ffmpeg.

```sh
./build.sh            # both videos
./build.sh wide       # 16:9 only
./build.sh vertical   # 9:16 only
```

The videos and intermediate files are not committed.

## Files

- `index.html`: scenes, timing and animation of the 16:9 video
- `prepv.py`: turns `index.html` into the vertical `v.html` and adds the call to action
- `prep.py`: textures, halftone cutouts and map paths
- `words.js`, `cta.js`: caption and call-to-action timings
- `audio.py`, `audiov.py`: voice, music and sound effect mix
- `render.js`, `renderv.js`: frame rendering; `node render.js stills 3.5 20` writes single frames to `stills/`
- `search.py`, `dl.py`: Wikimedia Commons search and download helpers

## Credits

Photos from Wikimedia Commons, resized here and cropped and halftoned in the video:

- `img/night.jpg`: [Night at Esil District, Astana](https://commons.wikimedia.org/wiki/File:Night_at_Esil_District,_Astana_(P1190721).jpg), Matti Blume, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `img/metro.jpg`: [Light metro, Astana](https://commons.wikimedia.org/wiki/File:Light_metro,_Astana_(P1190708).jpg), Matti Blume, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `img/a12.jpg`: [Astana-2021-10 - 12](https://commons.wikimedia.org/wiki/File:Astana-2021-10_-_12.jpg), Vyacheslav Bukharov, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `img/khan1.jpg`: [Khan-Shatyr shopping mall](https://commons.wikimedia.org/wiki/File:Khan-Shatyr_shopping_mall.jpg), Dauren Nabijan, CC0

Map data: Natural Earth, public domain. Fonts: Oswald, PT Serif and Inter, SIL Open Font License (texts in `fonts/`). Voice and music: generated with ElevenLabs, subject to its terms.
