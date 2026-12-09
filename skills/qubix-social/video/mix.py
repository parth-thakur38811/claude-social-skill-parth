"""mix.py - put the voice and music under the rendered video and master it.

    python mix.py video.tmp.mp4 voice.mp3 music.mp3 -o short01.mp4
    python mix.py video.tmp.mp4 voice.mp3 -o short01.mp4            # no music

House settings from production.md: music at 0.14 before ducking, ducked further while the voice
speaks (sidechain compression keyed on the voice), faded out over the last second, then the whole
mix normalised to -14 LUFS integrated with a -1.5 dB true-peak ceiling (two-pass loudnorm, so it
lands on target). The voice starts at 0:00 with the picture. The output is exactly as long as the
video, whose stream is copied, not re-encoded.

Not done here: the logo click and typing sounds. Place those in the music or voice track first,
or add them as their own inputs.
"""
import json, os, re, subprocess, sys

MUSIC_VOL = 0.14
# ducking: about 6 dB off the music under a voice speaking near -18 dB, back up 350 ms after it stops
DUCK = "threshold=0.05:ratio=4:attack=20:release=350"
LUFS, TRUE_PEAK, LRA = -14.0, -1.5, 11.0
STEREO = "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo"

def ffmpeg(args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")

def duration(path):
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", ffmpeg(["-i", path]).stderr)
    if not m: sys.exit(f"ffmpeg could not read {path}")
    h, mi, s = m.groups()
    return int(h) * 3600 + int(mi) * 60 + float(s)

def mix_graph(music, dur):
    """The voice (and ducked music), padded or trimmed to the video's length, as [mix]."""
    fit = f"apad=whole_dur={dur},atrim=0:{dur}"
    if not music:
        return f"[1:a]{STEREO},{fit}[mix]"
    # the key is padded to the full length: if it ended with the voice, the music would stop there too
    return (f"[1:a]{STEREO},asplit=2[vo][k];[k]apad=whole_dur={dur}[key];"
            f"[2:a]{STEREO},volume={MUSIC_VOL},atrim=0:{dur},afade=t=out:st={max(0, dur - 1)}:d=1[mus];"
            f"[mus][key]sidechaincompress={DUCK}[duck];"
            f"[vo][duck]amix=inputs=2:duration=longest:normalize=0,{fit}[mix]")

def main():
    a = sys.argv[1:]
    out = a[a.index("-o") + 1] if "-o" in a else None
    a = [x for i, x in enumerate(a) if x != "-o" and (i == 0 or a[i - 1] != "-o")]
    if not out or len(a) not in (2, 3) or not all(os.path.exists(x) for x in a):
        print(__doc__); sys.exit(1)
    video, voice, music = a[0], a[1], (a[2] if len(a) == 3 else None)
    dur = duration(video)
    vdur = duration(voice)
    if vdur > dur + 0.05:
        print(f"note: the voice is {vdur:.2f}s and the video {dur:.2f}s - the voice is cut at the end")
    inputs = ["-i", video, "-i", voice] + (["-i", music] if music else [])
    graph = mix_graph(music, dur)

    # pass 1: measure the mix
    target = f"I={LUFS}:TP={TRUE_PEAK}:LRA={LRA}"
    r = ffmpeg(inputs + ["-filter_complex", f"{graph};[mix]loudnorm={target}:print_format=json[a]",
                         "-map", "[a]", "-f", "null", "-"])
    found = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr)
    if r.returncode or not found: sys.exit("loudness pass failed:\n" + r.stderr[-1500:])
    m = json.loads(found[-1])

    # pass 2: normalise with the measured values, keep the picture as it is. loudnorm only scales
    # linearly (no pumping, lands on target) when the target range is at least the measured one.
    lra = min(20.0, max(LRA, float(m["input_lra"])))
    norm = (f"loudnorm=I={LUFS}:TP={TRUE_PEAK}:LRA={lra}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
            f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
            f"offset={m['target_offset']}:linear=true:print_format=json,aresample=48000")
    r = ffmpeg(["-y"] + inputs + ["-filter_complex", f"{graph};[mix]{norm}[a]",
                                  "-map", "0:v:0", "-map", "[a]", "-c:v", "copy",
                                  "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
    if r.returncode: sys.exit("mix failed:\n" + r.stderr[-1500:])
    done = re.findall(r"\{[^{}]*\"output_i\"[^{}]*\}", r.stderr)
    got = f"{float(json.loads(done[-1])['output_i']):.1f}" if done else "?"
    print(f"{out}: {dur:.2f}s, voice{' + music' if music else ''}, "
          f"{float(m['input_i']):.1f} -> {got} LUFS (target {LUFS:.0f})")
    if done and abs(float(got) - LUFS) > 1:
        print("note: more than 1 LU off target - usually a very quiet or very uneven voice track")

if __name__ == "__main__":
    main()
