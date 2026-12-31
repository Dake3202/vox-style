# Kazakh Cinematic: 3D мультфильм

Қараңғы фэнтези стиліндегі қазақша 3D анимация. Кейіпкерлер кодпен мүсінделеді (SDF → mesh → жүн талшықтары), Blender-де (`bpy`, Cycles) рендерленеді, фоны, монтажы және дыбысы Python мен FFmpeg арқылы жиналады.

## Жинау

Python 3.13 және ffmpeg керек.

```sh
python -m venv .venv && .venv/bin/pip install -r requirements.txt
PYTHON=.venv/bin/python ./build.sh shot01 shot02
```

Нәтижесі: `final/shot01_test.mp4`. Видео мен кадрлар репозиторийге салынбайды. Рендер 4 ядролы CPU-да шамамен 65 минут алады.

## Құрылымы

- `docs/`: үлгінің талдауы мен storyboard
- `characters/`: `sdf.py` мүсіндеу, `fur.py` жүн, `wolf.py`, `hare.py`
- `environments/night.py`: ай, бұлт, ағаш, тұман қабаттары
- `scenes/shot01.py`: ұзақтығы, камера және риг анимациясы, `pose(t)`
- `scripts/voice.py`: дауыс өңдеу, lip sync, музыка, эффект, микс
- `rigs/`: кейіпкер ригтері және ортақ Blender құралдары (`kit.py`)
- `scripts/render_shot.py`: сахнаны рендерлеу
- `scripts/sound.py`: ортақ дыбыс құралдары; `voice*.py`: әр сахнаның дыбысы
- `scripts/endcard.py`: соңғы шақыру карточкасы
- `scripts/composite.py`: композит, тұман, color grading
- `scripts/analyze.py`: үлгі видеоны талдау
- `audio/`: `wolf_voice.mp3` қасқырдың дауысы (ElevenLabs Voice Design, eleven_ttv_v4), фильмдегі барлық сөзімен
- `audio/`: `hero_voice.mp3` жас қоян (Nur), `old_voice.mp3` кәрі қоян (Koke), `fox_voice.mp3` түлкі (Azhar), `crowd_voice.mp3` көжек пен тобыр (Bibi), `narrator_voice.mp3` баяндаушы (Adi): 5–28-сахналардың барлық сөзі (ElevenLabs, eleven_v4)
- `assets/`, `animations/`: кейінгі сахналарға арналған

Музыка мен эффектілер толық синтезделген.
