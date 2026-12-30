# Kazakh Cinematic: 3D мультфильм

Қараңғы фэнтези стиліндегі қазақша 3D анимация. Кейіпкерлер кодпен мүсінделеді (SDF → mesh → жүн талшықтары), Blender-де (`bpy`, Cycles) рендерленеді, фоны, монтажы және дыбысы Python мен FFmpeg арқылы жиналады.

## Жинау

Python 3.13 және ffmpeg керек.

```sh
python -m venv .venv && .venv/bin/pip install -r requirements.txt
PYTHON=.venv/bin/python ./build.sh
```

Нәтижесі: `final/shot01_test.mp4`. Видео мен кадрлар репозиторийге салынбайды. Рендер 4 ядролы CPU-да шамамен 45 минут алады.

## Құрылымы

- `docs/`: үлгінің талдауы мен storyboard
- `characters/`: `sdf.py` мүсіндеу, `fur.py` жүн, `wolf.py`, `hare.py`
- `environments/night.py`: ай, бұлт, ағаш, тұман қабаттары
- `scenes/shot01.py`: ұзақтығы, камера және риг анимациясы, `pose(t)`
- `scripts/voice.py`: дауыс өңдеу, lip sync, музыка, эффект, микс
- `scripts/render_shot.py`: Blender риг, жарық, рендер
- `scripts/composite.py`: композит, тұман, color grading
- `scripts/analyze.py`: үлгі видеоны талдау
- `audio/`: `wolf_voice.mp3` қасқырдың дауысы (ElevenLabs Voice Design, eleven_ttv_v4), фильмдегі барлық сөзімен
- `assets/`, `animations/`: кейінгі сахналарға арналған

Музыка мен эффектілер толық синтезделген.
