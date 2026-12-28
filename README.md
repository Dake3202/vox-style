# vox-style

Fast-cut, Vox-style explainer videos about Astana, Shymkent, Almaty and Kyzylorda, in Kazakh. They are drawn in HTML, rendered frame by frame in Chromium and assembled with ffmpeg.

| Output | Size | Length |
| --- | --- | --- |
| `astana_vox_45s.mp4` | 1920×1080 | 45 s |
| `astana_vox_9x16.mp4` | 1080×1920, with a closing call to action | 49.5 s |
| `shymkent/shymkent_vox_9x16.mp4` | 1080×1920, with a closing call to action | 49 s |
| `almaty/almaty_vox_9x16.mp4` | 1080×1920, presented by a talking apple, with a closing call to action | 45.5 s |
| `kyzylorda/kyzylorda_9x16.mp4` | 1080×1920, monochrome poster style, with a closing call to action | 37.5 s |
| `remont/remont_9x16.mp4` | 1080×1920, renovation service ad with stock photos and a "Ремонт" call to action | 20 s |

## Build

Needs Python 3 with NumPy and Pillow, Node.js with Playwright and its Chromium, and ffmpeg.

```sh
./build.sh            # both Astana videos
./build.sh wide       # 16:9 only
./build.sh vertical   # 9:16 only
./shymkent/build.sh   # Shymkent
./almaty/build.sh     # Almaty
./kyzylorda/build.sh  # Kyzylorda
./remont/build.sh     # Renovation ad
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
- `shymkent/`: the Shymkent video, with its own scenes, audio mix and photos; it shares `fonts/`, `data/`, `prep.py` and the music
- `almaty/`: the Almaty video; `scenes.js` holds the apple character and scenes, `prep.py` also makes the lip-sync envelope from the voice
- `kyzylorda/`: the Kyzylorda video; `scenes.js` holds the scenes, `timing.json` the phrase and cut times, and `cutout.py` made the greyscale cutouts (needs `rembg`, not needed to build)
- `remont/`: the renovation ad; `timing.json` holds the phrase and cut times, `scenes.js` the scenes. Replace the files in `img/` to use other photos

## Credits

Photos from Wikimedia Commons, resized here and cropped and halftoned in the video:

- `img/night.jpg`: [Night at Esil District, Astana](https://commons.wikimedia.org/wiki/File:Night_at_Esil_District,_Astana_(P1190721).jpg), Matti Blume, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `img/metro.jpg`: [Light metro, Astana](https://commons.wikimedia.org/wiki/File:Light_metro,_Astana_(P1190708).jpg), Matti Blume, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `img/a12.jpg`: [Astana-2021-10 - 12](https://commons.wikimedia.org/wiki/File:Astana-2021-10_-_12.jpg), Vyacheslav Bukharov, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `img/khan1.jpg`: [Khan-Shatyr shopping mall](https://commons.wikimedia.org/wiki/File:Khan-Shatyr_shopping_mall.jpg), Dauren Nabijan, CC0
- `shymkent/img/citadel.jpg`: [Shymkent Citadel 2019](https://commons.wikimedia.org/wiki/File:Shymkent_Citadel_2019.jpg), Yakov Fedorov, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `shymkent/img/park.jpg`: [Шымкент, центральный парк сверху](https://commons.wikimedia.org/wiki/File:Шымкент,_центральный_парк_сверху.jpg), Nikolai Bulykin, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `shymkent/img/ordabasy.jpg`: [Ordabasy Plaza (Shymkent)](https://commons.wikimedia.org/wiki/File:Ordabasy_Plaza_(Shymkent).jpg), Rassim, CC0
- `shymkent/img/old.jpg`: [Western Section of Chimkent, View from the Citadel](https://commons.wikimedia.org/wiki/File:Syr_Darya_Oblast._Western_Section_of_Chimkent,_View_from_the_Citadel_WDL11001.png), A. L. Kun, public domain
- `almaty/img/ruins.jpg` (cropped): [Верный. Развалины собора](https://commons.wikimedia.org/wiki/File:Верный._Развалины_собора.(N1136)Ордэн,1887-1888гг.Альбом.1-4.Кавказ_и_Ср.Азия_147b4f9302_o.jpg), Ф. Ордэн, public domain
- `almaty/img/medeu.jpg` (cropped): [Medeu Skating Rink in Almaty Kazakhstan](https://commons.wikimedia.org/wiki/File:Medeu_Skating_Rink_in_Almaty_Kazakhstan.jpg), Ninaras, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- `almaty/img/wild.jpg`: [Malus sieversii kz01](https://commons.wikimedia.org/wiki/File:Malus_sieversii_kz01.jpg), Krzysztof Ziarnek, Kenraiz, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `kyzylorda/img/tower.png`, `akmeshit.png` (cut out, greyscale): [водонапорная башня](https://commons.wikimedia.org/wiki/File:Кызылорда,_водонапорная_башня_на_станции.jpg), [Акмешит](https://commons.wikimedia.org/wiki/File:Кызылорда,_Акмешит.jpg), Nikolai Bulykin, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `kyzylorda/img/rice.png` (cut out, greyscale): [Oryza sativa of Kadavoor](https://commons.wikimedia.org/wiki/File:Oryza_sativa_of_Kadavoor.jpg), Jeevan Jose, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- `kyzylorda/img/kauz.png`: [A Musician Playing a Kauz](https://commons.wikimedia.org/wiki/File:Pastimes_of_Central_Asians._A_Musician_Playing_a_Kauz,_a_Small_Two-Stringed_Instrument_with_a_Bow_WDL10823.png), Turkestan Album, public domain
- `kyzylorda/img/ship.png`, `man.png`, `station.jpg`: [Aralship2](https://commons.wikimedia.org/wiki/File:Aralship2.jpg), [Qyzylorda station](https://commons.wikimedia.org/wiki/File:Qyzylorda_station.jpg), Staecker, public domain
- `kyzylorda/img/rocket.png`, `earth.png`: [Soyuz TMA-9 launch](https://commons.wikimedia.org/wiki/File:Soyuz_TMA-9_launch.jpg), NASA/Bill Ingalls, [The Blue Marble](https://commons.wikimedia.org/wiki/File:The_Blue_Marble_(remastered).jpg), NASA/Apollo 17 crew, public domain
- `remont/img/old_kitchen.jpg`: [During - day 1 of demoltion](https://www.flickr.com/photos/65641351@N02/9396187745), KatherineBenfante, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), via Open Images
- `remont/img/old_wall.jpg`: [Our old office (5th floor) is getting a makeover.](https://www.flickr.com/photos/dpstyles/5261544820), dennis crowley, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), via Open Images
- `remont/img/old_floor.jpg`: [Floor from above](https://www.flickr.com/photos/hiddenloop/4854671189), Matthew Hutchinson, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), via Open Images
- `remont/img/new_kitchen.jpg`: [img2](https://www.flickr.com/photos/graemenewcomb/1411998044), Graeme Newcomb, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), via Open Images
- `remont/img/wall.jpg`: [Harborside Lofts](https://www.flickr.com/photos/hobokencondos/3619883593), Walter Burns, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), via Open Images
- `remont/img/floor.jpg`: [とても気に入ってたけれど 僕の暮らしは納まらなくなりました さらば402号](https://www.flickr.com/photos/sunatomohisa/14823979887), tomohisa suna, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), via Open Images
- `remont/img/ceiling.jpg`: [Maluna](https://www.flickr.com/photos/the_robio/6429765263), the_robio, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), via Open Images
- `remont/img/light.jpg`: [Lobby](https://www.flickr.com/photos/byrnessite/12334438263), Tom Byrne, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), via Open Images
- `remont/img/final.jpg`: [IMG_0328.jpg](https://www.flickr.com/photos/kevinmarsh/12255073776/), Kevin Marsh, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), via Open Images

Map data: Natural Earth, public domain. Fonts: Oswald, PT Serif and Inter, SIL Open Font License (texts in `fonts/`). Voice and music: generated with ElevenLabs, subject to its terms.
