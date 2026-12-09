# qubix-social

A Claude plugin that turns Claude into a small video team for a YouTube and Instagram channel: topic research, fact-checking, scripts with a hook scorer, ElevenLabs voice-over, a Python + ffmpeg editing pipeline for 9:16 Shorts, publishing checklists, and a weekly review.

Two formats, made separately and only when you ask: long videos for YouTube, Shorts (Reels) for Instagram. A Short is never cut out of a long video.

It was built for [Qubix Network](https://www.youtube.com/@QubixNetwork), a short-documentary channel for Indian students weighing a tech career. The voice and house style in `voice.md` and `video/production.md` are Qubix's. Change them to fit your channel.

## Install

### Claude Code

This repository is a plugin marketplace (`qubix-network`) holding one plugin (`qubix-social`). In Claude Code:

```
/plugin marketplace add parth-thakur38811/claude-social-skill-parth
/plugin install qubix-social@qubix-network
```

or from a terminal:

```
claude plugin marketplace add parth-thakur38811/claude-social-skill-parth
claude plugin install qubix-social@qubix-network
```

Restart Claude Code, and the skill is available as `qubix-social:qubix-social`. Get later versions with `claude plugin marketplace update qubix-network` and then `claude plugin update qubix-social@qubix-network`.

### Claude.ai or the Claude app

Zip the `skills/qubix-social` folder so `SKILL.md` sits at the top of the zip, and add the zip as a skill.

### Then

Fill in the placeholders: `<CHANNEL_ID>` in `youtube/publishing.md`, the folders in `video/production.md`, and your targets in `review.md` (all under `skills/qubix-social/`).

Requirements for the video pipeline: Python 3 with Pillow and NumPy, ffmpeg, pocketsphinx, the Anton and Inter fonts (free on Google Fonts; put them in `video/fonts/`, or set `QUBIX_FONTS` to their folder), and an ElevenLabs account for the voice.

## What's inside

| Path | What it does |
| --- | --- |
| `.claude-plugin/plugin.json` | The plugin's manifest |
| `.claude-plugin/marketplace.json` | Makes this repository a marketplace listing the plugin |
| `skills/qubix-social/` | The skill. Every path below is inside it |
| `SKILL.md` | Entry point: the two formats, the rules every task follows, a map of the modes, the publishing rules |
| `voice.md` | Audience, tone, words to use and avoid, format |
| `video/production.md` | Voice settings, house style, how a video is rendered |
| `video/align_words.py` | Word-level alignment of narration to audio (pocketsphinx, offline); `example_script.txt` is Short 01's narration |
| `video/example_short_renderer.py` | Full renderer for a 9:16 Short: captions, document cards, highlights |
| `video/mix.py` | Voice and music under the rendered video, music ducked, mastered to -14 LUFS |
| `youtube/` | Ten modes for long videos (script, package, edit, chapters, SEO, comments, plan, retention, viral, audit) and the upload checklist |
| `instagram/reels.md` | How to write a Short |
| `instagram/publishing.md` | What drives Reels reach, captions, AI labels |
| `review.md` | Weekly review: what to read and when to act |

## Ground rules built in

- Nothing is published without the owner's go-ahead in that chat.
- The owner does every sign-in, password and payment. The skill never spends money.
- No bought or automated engagement.
- Every claim is checked against its original source. Every voice, clip, track and sound effect is credited.
- AI labels are turned on where YouTube and Instagram require them.

## Credits and licence

The YouTube modes in `skills/qubix-social/youtube/` (the `yt-*` folders) are adapted from work by **Jake Schincariol**, used under the MIT License. His copyright notice is kept in `skills/qubix-social/youtube/LICENSE`. They have been adapted and folded into this skill's pipeline. `instagram/reels.md` also adapts part of his yt-shorts mode.

Everything else is © 2026 Qubix Network and released under the MIT License in `LICENSE`.

ElevenLabs, YouTube and Instagram are trademarks of their owners. This project is not affiliated with them.
