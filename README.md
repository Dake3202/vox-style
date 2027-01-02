# vox-style

Fast-cut, Vox-style explainer videos about Astana and Shymkent, in Kazakh. They are drawn in HTML, rendered frame by frame in Chromium and assembled with ffmpeg.

| Output | Size | Length |
| --- | --- | --- |
| `astana_vox_45s.mp4` | 1920×1080 | 45 s |
| `astana_vox_9x16.mp4` | 1080×1920, with a closing call to action | 49.5 s |
| `shymkent/shymkent_vox_9x16.mp4` | 1080×1920, with a closing call to action | 49 s |
| `qyshu/qyshu_9x16.mp4` | 1080×1920, health tips over plain photos, with a closing call to action | 40 s |
| `nazarbayev/nazarbayev_9x16.mp4` | 1080×1920, eight biography facts about Nursultan Nazarbayev over plain photos | 50 s |
| `zhanazhyl/zhanazhyl_9x16.mp4` | 1080×1920, hand-drawn cartoon: six things to do in the two days before New Year | 45 s |
| `qantar/qantar_9x16.mp4`, `qantar/cover.png` | 1080×1920, hand-drawn cartoon: five steps for the first day of the year, with a cover image | 38 s |
| `tungi/tungi_9x16.mp4`, `tungi/cover.png` | 1080×1920, paper collage: what happens after midnight on New Year's Eve; music and effects only, no voiceover | 39.6 s |
| `maqsat/maqsat_9x16.mp4`, `maqsat/cover.png` | 1080×1920, paper collage: why goals die before February and what to do instead; music and effects only, no voiceover | 35 s |
| `derek/derek_9x16.mp4`, `derek/cover.png` | 1080×1920, paper collage: five facts about New Year around the world; music and effects only, no voiceover | 35 s |
| `metro/metro_9x16.mp4`, `metro/cover.png` | 1080×1920, paper collage about the Almaty metro with two voices | 35 s |
| `baiqonyr/baiqonyr_9x16.mp4`, `baiqonyr/cover.png` | 1080×1920, paper collage about how Baikonur got its name, with two voices | 35 s |

## Build

Needs Python 3 with NumPy and Pillow, Node.js with Playwright and its Chromium, and ffmpeg.

```sh
./build.sh            # both Astana videos
./build.sh wide       # 16:9 only
./build.sh vertical   # 9:16 only
./shymkent/build.sh   # Shymkent
./qyshu/build.sh      # itching health tips
./nazarbayev/build.sh # Nazarbayev biography facts
./zhanazhyl/build.sh  # New Year cartoon
./qantar/build.sh     # 1 January cartoon and its cover
./tungi/build.sh      # after-midnight collage and its cover
./maqsat/build.sh     # goals collage and its cover
./derek/build.sh      # New Year facts collage and its cover
./metro/build.sh      # Almaty metro collage and its cover
./baiqonyr/build.sh   # Baikonur name collage and its cover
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
- `qyshu/`: the health tips video; `timing.py` holds the voiceover sections and caption timings
- `nazarbayev/`: the Nazarbayev biography facts video, same layout as `qyshu/`
- `zhanazhyl/`: the New Year cartoon; all artwork is drawn in code in `index.html`, one function per scene, and scene starts are in `timing.py`
- `qantar/`: the 1 January cartoon, same layout as `zhanazhyl/`; adds camera drift, shifting scene changes and `cover()` for the cover image
- `tungi/`: the after-midnight collage; `prep.py` cuts out the photos, `audio.py` mixes music and effects, and cuts follow the music's 100 bpm beat
- `maqsat/`: the goals collage, same layout as `tungi/`, whose textures and helpers it uses; animal photos come from `qyshu/img/` and `tungi/img/`. The 66-day average (18 to 254) is from [Lally et al., UCL](https://www.ucl.ac.uk/news/2009/aug/how-long-does-it-take-form-habit)
- `derek/`: the New Year facts collage, same layout; `prep.py` draws the map from `data/`, photos come from `tungi/img/`. Times are for Kazakhstan (UTC+5)
- `metro/`: the Almaty metro collage; `timing.py` places the turns of `audio/voice.mp3`, and scenes follow them. Textures and animal cut-outs come from `tungi/`
- `baiqonyr/`: the Baikonur name collage, same layout as `metro/`; `prep.py` draws the map and the cut-outs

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
- `qyshu/img/hook.jpg`: [Baby Mandrill Scratching (19716671915)](https://commons.wikimedia.org/wiki/File:Baby_Mandrill_Scratching_%2819716671915%29.jpg), Eric Kilby, CC BY-SA 2.0
- `qyshu/img/shy.jpg`: [Gotta ditch that itch (14022782844)](https://commons.wikimedia.org/wiki/File:Gotta_ditch_that_itch_%2814022782844%29.jpg), Korona Lacasse, CC BY 2.0
- `qyshu/img/what.jpg`: [Gorilla Scratching Head](https://commons.wikimedia.org/wiki/File:Gorilla_Scratching_Head.jpg), Steven Straiton, CC BY 2.0
- `qyshu/img/stop.jpg`: [Fur seal sitting on a rock, scratching itself](https://commons.wikimedia.org/wiki/File:Fur_seal_sitting_on_a_rock%2C_scratching_itself.jpg), Pseudopanax, public domain
- `qyshu/img/water.jpg`: [High speed shower filtered](https://commons.wikimedia.org/wiki/File:High_speed_shower_filtered.jpg), JovanCormac, CC BY 2.0
- `qyshu/img/towel.jpg`: [Zusammengelegte Handtücher](https://commons.wikimedia.org/wiki/File:Zusammengelegte_Handt%C3%BCcher.jpg), Mattes, public domain
- `qyshu/img/cotton.jpg`: [BozenFrischeUnterhosen](https://commons.wikimedia.org/wiki/File:BozenFrischeUnterhosen.jpg), Stefan Oemisch, cropped and extended, CC BY-SA 4.0
- `qyshu/img/chili.jpg`: ['Red chilli](https://commons.wikimedia.org/wiki/File:%27Red_chilli.jpg), Arivumathi, CC0
- `qyshu/img/coffee.jpg`: [Cup of coffee on the table and woman playing guitar in a blurry background](https://commons.wikimedia.org/wiki/File:Cup_of_coffee_on_the_table_and_woman_playing_guitar_in_a_blurry_background.jpg), Shixart1985, CC BY 2.0
- `qyshu/img/night.jpg`: [Cat at night - Valletta](https://commons.wikimedia.org/wiki/File:Cat_at_night_-_Valletta.jpg), Angie Balzan, CC BY-SA 4.0
- `qyshu/img/worm.jpg`: [Enterobius vermicularis](https://commons.wikimedia.org/wiki/File:Enterobius_vermicularis.png), DPDx, PHIL, public domain
- `qyshu/img/doctor.jpg`: [Female doctor listens to the patient using a stethoscope closeup](https://commons.wikimedia.org/wiki/File:Female_doctor_listens_to_the_patient_using_a_stethoscope_closeup.jpg), Shixart1985, CC BY 2.0
- `qyshu/img/end.jpg`: [California sea lion (Zalophus californianus) Catalina itchy baby](https://commons.wikimedia.org/wiki/File:California_sea_lion_%28Zalophus_californianus%29_Catalina_itchy_baby.jpg), Kiloueka, CC0
- `nazarbayev/img/inaug.jpg`: [Egemen Archive Nazarbayev Innaugration](https://commons.wikimedia.org/wiki/File:Egemen_Archive_Nazarbayev_Innaugration.jpg), EgemenMedia, CC BY-SA 4.0
- `nazarbayev/img/cis.jpg`: [Egemen Archive Nazarbayev and CIS leaders](https://commons.wikimedia.org/wiki/File:Egemen_Archive_Nazarbayev_and_CIS_leaders.jpg), EgemenMedia, CC BY-SA 4.0
- `nazarbayev/img/y2019.jpg`: [Nursultan Nazarbayev (2019-05-29)](https://commons.wikimedia.org/wiki/File:Nursultan_Nazarbayev_%282019-05-29%29.jpg), kremlin.ru, CC BY 4.0
- `nazarbayev/img/village.jpg`: [Saty 02](https://commons.wikimedia.org/wiki/File:Saty_02.jpg), Adam Harangozó, CC BY-SA 4.0
- `nazarbayev/img/furnace.jpg`: [A blast furnace](https://commons.wikimedia.org/wiki/File:A_blast_furnace.jpg), Viktor Mácha, CC BY 2.0
- `nazarbayev/img/temirtau.jpg`: [Mittal Steel in Temirtau](https://commons.wikimedia.org/wiki/File:Mittal_Steel_in_Temirtau.JPG), Wassily, CC BY-SA 3.0
- `nazarbayev/img/wrestle.jpg`: [Kurash at village. Uzbek national sport](https://commons.wikimedia.org/wiki/File:Kurash_at_village._Uzbek_national_sport.jpg), Sinchalak Musulmon, CC BY-SA 4.0
- `nazarbayev/img/almaty.jpg`: [Almaty Republic Square (1)](https://commons.wikimedia.org/wiki/File:Almaty_Republic_Square_%281%29.jpg), Radosław Botev, CC BY 3.0 PL
- `nazarbayev/img/baiterek.jpg`: [Baiterek August](https://commons.wikimedia.org/wiki/File:Baiterek_August.jpg), Quarot, CC0
- `nazarbayev/img/night.jpg`, `khan.jpg`: copies of `img/night.jpg` (Matti Blume, CC BY-SA 4.0) and `img/khan1.jpg` (Dauren Nabijan, CC0)
- `tungi/img/fire.jpg`: [Auckland NZ New Year 2023 Fireworks](https://commons.wikimedia.org/wiki/File:Auckland_NZ_New_Year_2023_Fireworks.jpg), Username206, CC BY-SA 4.0
- `tungi/img/h2.jpg`: [Mère macaque japonais et juvéniles](https://commons.wikimedia.org/wiki/File:M%C3%A8re_macaque_japonais_et_juv%C3%A9niles.jpg), Madame Tatillonne, cut out, CC BY-SA 4.0
- `tungi/img/cheeks.jpg`: [Cheeks](https://commons.wikimedia.org/wiki/File:Cheeks.JPG), Raining128, cut out, CC BY-SA 3.0
- `tungi/img/dance.jpg`: [Blue-footed boobies dancing (15984072715)](https://commons.wikimedia.org/wiki/File:Blue-footed_boobies_dancing_%2815984072715%29.jpg), Pavel Kirillov, cut out, CC BY-SA 2.0
- `tungi/img/salad.jpg`: [Olivier salad](https://commons.wikimedia.org/wiki/File:Olivier_salad.jpg), Eugene Kim, cut out, CC BY 2.0
- `tungi/img/cat2.jpg`: [Cat Naps (51852082630)](https://commons.wikimedia.org/wiki/File:Cat_Naps_%2851852082630%29.jpg), Dennis Sylvester Hurd, cut out, CC0
- `metro/img/big.jpg`: [Almaty, Kazakhstan (Алматы, Қазақстан) 🇰🇿 - Metro 2026 - 2](https://commons.wikimedia.org/wiki/File:Almaty%2C_Kazakhstan_%28%D0%90%D0%BB%D0%BC%D0%B0%D1%82%D1%8B%2C_%D2%9A%D0%B0%D0%B7%D0%B0%D2%9B%D1%81%D1%82%D0%B0%D0%BD%29_%F0%9F%87%B0%F0%9F%87%BF_-_Metro_2026_-_2.jpg), Sharon Hahn Darlin, CC BY 4.0
- `metro/img/a3.jpg`: [Almaty, Kazakhstan (Алматы, Қазақстан) 🇰🇿 - Metro 2026 - 3](https://commons.wikimedia.org/wiki/File:Almaty%2C_Kazakhstan_%28%D0%90%D0%BB%D0%BC%D0%B0%D1%82%D1%8B%2C_%D2%9A%D0%B0%D0%B7%D0%B0%D2%9B%D1%81%D1%82%D0%B0%D0%BD%29_%F0%9F%87%B0%F0%9F%87%BF_-_Metro_2026_-_3.jpg), Sharon Hahn Darlin, CC BY 4.0
- `baiqonyr/img/launch.jpg`: [Soyuz TMA-13 lift off with Expedition 18 crew from Baikonur Cosmodrome](https://commons.wikimedia.org/wiki/File:Soyuz_TMA-13_lift_off_with_Expedition_18_crew_from_Baikonur_Cosmodrome.jpg), NASA/Bill Ingalls, public domain
- `baiqonyr/img/u2.jpg`: [Lockheed U-2 full view](https://commons.wikimedia.org/wiki/File:Lockheed_U-2_full_view.jpg), public domain
- `baiqonyr/img/gagarin.jpg`: [Yuri Gagarin (1961) - Restoration](https://commons.wikimedia.org/wiki/File:Yuri_Gagarin_%281961%29_-_Restoration.jpg), Arto Jousi, public domain

Map data: Natural Earth, public domain. Fonts: Oswald, PT Serif, Inter and Shantell Sans, SIL Open Font License (texts in `fonts/`). Voice and music: generated with ElevenLabs, subject to its terms; the voices in `metro/` and `baiqonyr/` with vidIQ.
