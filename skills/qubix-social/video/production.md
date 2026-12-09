# Making a video

## Voice
ElevenLabs text to speech, voice "Brady J - Engaging E-Learning Tutor", Eleven v4, stability 50, similarity 75. One credit per character. Use "we", not "I". The download lands in Downloads.

## House style (9:16, 1080x1920, 30 fps)
The numbers here, the renderer and `mix.py` are built for Shorts (Instagram, 9:16). Long videos (YouTube) are 16:9, 1920x1080, with the same look; move positions such as the subtitle line to suit the wider frame. There is no long-video renderer yet.

- Logo zoom-out with a click for half a second while the first words play, and again at the end with the handle.
- Anton caps for big text, white then yellow (#FFDE00). Inter Bold subtitles, two or three words, current word yellow, at y 1400 so the app's buttons do not cover them.
- Real screenshots of reports and articles on white rounded cards over dark, source and date above, yellow highlight sweeping as the words are spoken, typing sound underneath.
- Real stock footage, darkened with a vignette. Little or no generated imagery.
- Name tag (Anton, yellow bar) when a public figure appears.
- Yellow progress bar on top; "(c) Qubix Network. All rights reserved." bottom-left.
- **Music low:** keep it well under the voice. Use volume 0.14 before ducking (gaps near -31 dB, speech near -18 dB). Master to -14 LUFS.

## How
1. **Align words to audio**, offline with pocketsphinx: `python align_words.py script.txt voice.mp3` writes `align.json`. `script.txt` is the narration exactly as spoken, numbers as words (`example_script.txt` is Short 01's). Any audio format works; it is converted for you. If it stops on unknown words, add them to `EXTRA` in `align_words.py` with their phones.
2. **Screenshots**: built-in browser at desktop size, raise the paragraph's font size to about 34px, capture, crop the scrollbar. They go in `shots/`.
3. **Footage**: any size or frame rate. The renderer fills 1080x1920 with a centre crop at 30 fps. Name each clip `f_<name>.mp4`.
4. **Fonts**: Anton and Inter (both free on Google Fonts). Put the files in `video/fonts/`, or set `QUBIX_FONTS` to their folder, or install them.
5. **Render**: draw frames in Python and pipe them to ffmpeg. `example_short_renderer.py` is the full code for Short 01; change the captions, scenes and highlights. `python example_short_renderer.py test 3.0 10.5` saves preview frames; run it with no arguments for `video.tmp.mp4`, which has no sound.
6. **Look at test frames first**: highlights cover whole words, nothing overlaps, sources readable.
7. **Mix**: `python mix.py video.tmp.mp4 voice.mp3 music.mp3 -o short.mp4` puts the voice and music under the picture, ducks the music under speech, and masters to -14 LUFS. Place the click and typing sounds in the music track first; the script does not.

## Assets
Fill in where your files live:
- Logo and click/typing sounds: `<ASSETS_DIR>`
- Stock clips (e.g. Pexels), music and sound effects (e.g. Mixkit, Pixabay), portraits (e.g. Wikimedia; credit each): `<MEDIA_DIR>`
- Finished videos: `<OUTPUT_DIR>`

## Licences
Only use media that is clearly free for commercial use, and credit it. **Do not use `506054__mellau__button-click-1.wav`: it is CC BY-NC (non-commercial).** Make a click in code instead.
