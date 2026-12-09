# Making a video

## Voice
ElevenLabs text to speech, voice "Brady J - Engaging E-Learning Tutor", Eleven v4, stability 50, similarity 75. One credit per character. Use "we", not "I". The download lands in Downloads.

## House style (9:16, 1080x1920, 30 fps)
- Logo zoom-out with a click for half a second while the first words play, and again at the end with the handle.
- Anton caps for big text, white then yellow (#FFDE00). Inter Bold subtitles, two or three words, current word yellow, at y 1400 so the app's buttons do not cover them.
- Real screenshots of reports and articles on white rounded cards over dark, source and date above, yellow highlight sweeping as the words are spoken, typing sound underneath.
- Real stock footage, darkened with a vignette. Little or no generated imagery.
- Name tag (Anton, yellow bar) when a public figure appears.
- Yellow progress bar on top; "(c) Qubix Network. All rights reserved." bottom-left.
- **Music low:** keep it well under the voice. Use volume 0.14 before ducking (gaps near -31 dB, speech near -18 dB). Master to -14 LUFS.

## How
1. Align words to audio: pocketsphinx forced alignment works offline (`align_words.py`); add unknown words such as "lakh" to its dictionary.
2. Screenshots: built-in browser at desktop size, raise the paragraph's font size to about 34px, capture, crop the scrollbar.
3. Draw frames in Python and pipe them to ffmpeg (`example_short_renderer.py` is the full code for Short 01; change the captions, scenes and highlights). About 30 seconds to render.
4. Look at test frames first: highlights cover whole words, nothing overlaps, sources readable.

## Assets
Fill in where your files live:
- Logo and click/typing sounds: `<ASSETS_DIR>`
- Stock clips (e.g. Pexels), music and sound effects (e.g. Mixkit, Pixabay), portraits (e.g. Wikimedia; credit each): `<MEDIA_DIR>`
- Finished videos: `<OUTPUT_DIR>`

## Licences
Only use media that is clearly free for commercial use, and credit it. **Do not use `506054__mellau__button-click-1.wav`: it is CC BY-NC (non-commercial).** Make a click in code instead.
