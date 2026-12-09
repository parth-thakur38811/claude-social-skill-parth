# qubix-social

A Claude skill that turns Claude into a small video team for a YouTube and Instagram channel: topic research, fact-checking, scripts with a hook scorer, ElevenLabs voice-over, a Python + ffmpeg editing pipeline for 9:16 Shorts and Reels, publishing checklists, and a weekly review.

It was built for [Qubix Network](https://www.youtube.com/@QubixNetwork), a short-documentary channel for Indian students weighing a tech career. The voice and house style in `voice.md` and `video/production.md` are Qubix's. Change them to fit your channel.

## What's inside

| Path | What it does |
| --- | --- |
| `SKILL.md` | Entry point: the pipeline and the publishing rules |
| `voice.md` | Audience, tone, words to use and avoid, format |
| `video/production.md` | Voice settings, house style, how a video is rendered |
| `video/align_words.py` | Word-level alignment of narration to audio (pocketsphinx, offline) |
| `video/example_short_renderer.py` | Full renderer for a 9:16 Short: captions, document cards, highlights |
| `youtube/` | Eleven modes (script, package, edit, shorts, chapters, SEO, comments, plan, retention, viral, audit) and the upload checklist |
| `instagram/publishing.md` | What drives Reels reach, captions, AI labels |
| `review.md` | Weekly review: what to read and when to act |

## Install

1. Download or clone this repo, then zip the folder so `SKILL.md` sits at its top level.
2. Add the zip as a skill in Claude, or put the folder in `~/.claude/skills/` for Claude Code.
3. Fill in the placeholders: `<CHANNEL_ID>` in `youtube/publishing.md`, the folders in `video/production.md`, and your targets in `review.md`.

Requirements for the video pipeline: Python 3 with Pillow and NumPy, ffmpeg, pocketsphinx, and an ElevenLabs account for the voice.

## Ground rules built in

- Nothing is published without the owner's go-ahead in that chat.
- The owner does every sign-in, password and payment. The skill never spends money.
- No bought or automated engagement.
- Every claim is checked against its original source. Every voice, clip, track and sound effect is credited.
- AI labels are turned on where YouTube and Instagram require them.

## Credits and licence

The YouTube modes in `youtube/` (the `yt-*` folders) are adapted from work by **Jake Schincariol**, used under the MIT License. His copyright notice is kept in `youtube/LICENSE`. They have been adapted and folded into this skill's pipeline.

Everything else is © 2026 Qubix Network and released under the MIT License in `LICENSE`.

ElevenLabs, YouTube and Instagram are trademarks of their owners. This project is not affiliated with them.
