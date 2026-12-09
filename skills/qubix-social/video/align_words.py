"""align_words.py - word timings for a voice-over, offline (pocketsphinx forced alignment).

    python align_words.py script.txt voice.mp3                  # writes align.json
    python align_words.py script.txt voice.mp3 -o short02.json

script.txt is the narration exactly as the voice says it: numbers as words ("twenty twenty two",
"six lakh"), letters spelled out ("a i", "i t"). Punctuation and capitals are ignored.
example_script.txt is the one for Short 01.

The audio can be anything ffmpeg reads (the ElevenLabs mp3 is fine). It is converted to the
16 kHz mono 16-bit WAV pocketsphinx needs; a WAV already in that format is used as it is.

Words missing from pocketsphinx's dictionary stop the run, listed, instead of quietly aligning
badly. Add each to EXTRA below with its phones (CMUdict style, e.g. 'lakh': 'L AE K').

Output: a JSON list of [word, start_seconds, end_seconds], one per word of the script, which is
what example_short_renderer.py reads. The run fails if the count does not match the script.
"""
import json, os, re, subprocess, sys, tempfile, wave

EXTRA = {'lakh': 'L AE K', 'lakhs': 'L AE K S', 'crore': 'K R AO R', 'crores': 'K R AO R Z',
         'freshers': 'F R EH SH ER Z', 'layoffs': 'L EY AO F S', 'payroll': 'P EY R OW L',
         'staffing': 'S T AE F IH NG'}

def script_words(path):
    return re.findall(r"[a-z]+(?:'[a-z]+)*", open(path, encoding='utf-8-sig').read().lower())

def wav16(src):
    """(path to a 16 kHz mono s16 wav, temp file to delete or None)"""
    try:
        with wave.open(src) as w:
            if (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (16000, 1, 2):
                return src, None
    except (wave.Error, EOFError):
        pass                                  # not a WAV, or not plain PCM: convert it
    fd, tmp = tempfile.mkstemp(suffix='.wav'); os.close(fd)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ar', '16000', '-ac', '1',
                        '-sample_fmt', 's16', tmp], capture_output=True, text=True)
    if r.returncode:
        os.remove(tmp); sys.exit(f'ffmpeg could not read {src}: {r.stderr.strip()}')
    return tmp, tmp

def main():
    a = sys.argv[1:]
    out_path = a[a.index('-o') + 1] if '-o' in a else 'align.json'
    a = [x for i, x in enumerate(a) if x != '-o' and (i == 0 or a[i - 1] != '-o')]
    if len(a) != 2 or not all(os.path.exists(x) for x in a):
        print(__doc__); sys.exit(1)
    words = script_words(a[0])
    if not words: sys.exit(f'no words in {a[0]}')

    import pocketsphinx as ps
    d = ps.Decoder(samprate=16000, loglevel='FATAL')
    unknown = sorted({w for w in words if d.lookup_word(w) is None and w not in EXTRA})
    if unknown:
        sys.exit('not in the dictionary - add these to EXTRA in align_words.py with their phones:\n  '
                 + ', '.join(unknown))
    for w in sorted(set(words)):
        if d.lookup_word(w) is None: d.add_word(w, EXTRA[w], True)
    d.set_align_text(' '.join(words))

    path, tmp = wav16(a[1])
    try:
        with wave.open(path) as w: audio = w.readframes(w.getnframes())
    finally:
        if tmp: os.remove(tmp)
    d.start_utt(); d.process_raw(audio, full_utt=True); d.end_utt()
    out = [(re.sub(r'\(\d+\)$', '', s.word), s.start_frame / 100, s.end_frame / 100) for s in d.seg()]
    out = [x for x in out if not x[0].startswith('<') and x[0] != '(NULL)']
    if len(out) != len(words):
        sys.exit(f'aligned {len(out)} of {len(words)} words - check the script matches the audio '
                 f'word for word, then run again')
    json.dump(out, open(out_path, 'w'))
    print(f'{len(out)} words, {out[-1][2]:.2f}s -> {out_path}')

if __name__ == '__main__':
    main()
